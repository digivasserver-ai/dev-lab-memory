#!/root/venvs/devlab-tui/bin/python
"""devlab_supervisor.py - cross-cutting service supervisor for the dev lab.

DESIGN CONTRACT (the whole point of this file)
    loop_watchdog.sh already supervises 22 services by /proc pattern, and it is
    itself supervised from Termux. A second daemon with restart_policy=always
    over the SAME services does not add redundancy - it adds a fight: each
    daemon reads the other's respawn as a crash and restart-loops the stack.
    It is also actively harmful for the WhatsApp bridge, which permits exactly
    one connection (a second `whatsapp serve` causes StreamReplaced).

    So this supervisor REFUSES to manage any service whose name or command
    already appears in loop_watchdog's SVC_TABLE. Refused services are recorded
    with state='refused' and are never started. That guard is the reason this
    file is safe to run; do not remove it.

    What is left for it to manage is genuinely uncovered work (device settings
    checks, ADB keepalive, one-shots). Visibility of the watchdog's own services
    belongs in the TUI, which reads /proc directly and starts nothing.

SIGNAL 36
    Guarded by SIG_IGN at import, and the launcher wrapper sets `trap '' 36`.

USAGE
    devlab_supervisor.py            run the daemon (foreground)
    devlab_supervisor.py --selftest  run guards + one status pass, then exit
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import signal
import sqlite3
import sys
import time
from pathlib import Path

try:
    signal.signal(signal.SIGRTMIN + 2, signal.SIG_IGN)
except (ValueError, OSError):  # pragma: no cover
    pass

DB = Path("/root/storage_map.db")
SOCK = Path("/tmp/devlab-supervisor.sock")
WATCHDOG = Path("/root/loop_watchdog.sh")

# Explicit column list: `SELECT *` returns 13 columns here and silently breaks
# any fixed-arity unpack (the build doc died on exactly that).
COLS = ("name", "cmd", "cwd", "env_json", "restart_policy",
        "restart_backoff_sec", "depends_on_json", "healthcheck_cmd",
        "healthcheck_interval_sec", "log_file", "user_visible")


def db(sql: str, params: tuple = (), fetch: bool = False):
    con = sqlite3.connect(DB, timeout=10)
    try:
        con.execute("PRAGMA journal_mode=WAL")
        cur = con.execute(sql, params)
        rows = cur.fetchall() if fetch else None
        con.commit()
        return rows
    finally:
        con.close()


def event(name: str, kind: str, detail: str = "") -> None:
    try:
        db("INSERT INTO supervisor_events(service_name,event_type,detail) VALUES(?,?,?)",
           (name, kind, detail))
    except sqlite3.Error:
        pass


# --------------------------------------------------------------------------
# The safety guard
# --------------------------------------------------------------------------
def watchdog_claims() -> tuple[set[str], list[str]]:
    """Names and command strings already owned by loop_watchdog.sh."""
    text = WATCHDOG.read_text(errors="replace")
    names: set[str] = set()
    cmds: list[str] = []
    m = re.search(r"SVC_TABLE=\((.*?)\n\)", text, re.S)
    if not m:
        return names, cmds
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line.startswith('"'):
            continue
        parts = line.strip('"').split("|")
        if len(parts) < 3:
            continue
        names.add(parts[0])
        names.add(parts[3])          # tag
        cmds.append(parts[1])
        cmds.append(parts[2])
    return names, cmds


def is_claimed(name: str, cmd: str, names: set[str], cmds: list[str]) -> str | None:
    """Return the reason a service is already supervised, or None."""
    if name in names:
        return "name '%s' is in loop_watchdog SVC_TABLE" % name
    norm = " ".join(name.replace("-", " ").replace("_", " ").split()).lower()
    for claim in names:
        c = " ".join(claim.replace("-", " ").replace("_", " ").split()).lower()
        if norm and norm == c:
            return "name '%s' collides with watchdog entry '%s'" % (name, claim)
    for c in cmds:
        if c and c.split()[0] in cmd:
            return "command overlaps watchdog entry '%s'" % c
    return None


# --------------------------------------------------------------------------
class Service:
    def __init__(self, row: tuple):
        for key, val in zip(COLS, row):
            setattr(self, key, val)
        self.env = json.loads(self.env_json) if self.env_json else {}
        self.depends_on = json.loads(self.depends_on_json) if self.depends_on_json else []
        self.desired = "running"
        self.proc = None
        self.pid = None
        self.state = "stopped"
        self.started_at = None
        self.last_health_ok = None
        self.last_health_at = None

    @property
    def backoff(self) -> float:
        return float(self.restart_backoff_sec or 5)

    async def start(self) -> None:
        if self.proc and self.proc.returncode is None:
            return
        env = os.environ.copy()
        env.update(self.env)
        log = Path(self.log_file or "/tmp/supervisor_%s.log" % self.name)
        log.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        try:
            self.proc = await asyncio.create_subprocess_shell(
                self.cmd, cwd=self.cwd or "/root", env=env,
                stdout=fd, stderr=fd, start_new_session=True)
        finally:
            os.close(fd)
        self.pid = self.proc.pid
        self.state = "running"
        self.started_at = int(time.time())
        event(self.name, "start", "pid=%d" % self.pid)
        self.persist()

    async def stop(self) -> None:
        if self.proc and self.proc.returncode is None:
            self.proc.terminate()
            try:
                await asyncio.wait_for(self.proc.wait(), timeout=5)
            except asyncio.TimeoutError:
                self.proc.kill()
                await self.proc.wait()
        self.state = "stopped"
        self.pid = None
        event(self.name, "stop")
        self.persist()

    async def health(self) -> bool:
        self.last_health_at = int(time.time())
        if not self.healthcheck_cmd:
            self.last_health_ok = True
            return True
        try:
            p = await asyncio.create_subprocess_shell(
                self.healthcheck_cmd,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL)
            await asyncio.wait_for(p.wait(), timeout=10)
            ok = p.returncode == 0
        except Exception:
            ok = False
        self.last_health_ok = ok
        if not ok:
            event(self.name, "health_fail")
        self.persist()
        return ok

    def persist(self) -> None:
        try:
            db("INSERT INTO supervisor_actual(service_name,pid,state,exit_code,"
               "started_at,last_healthcheck_at,last_healthcheck_ok,updated_at) "
               "VALUES(?,?,?,?,?,?,?,?) "
               "ON CONFLICT(service_name) DO UPDATE SET pid=excluded.pid,"
               "state=excluded.state,exit_code=excluded.exit_code,"
               "last_healthcheck_at=excluded.last_healthcheck_at,"
               "last_healthcheck_ok=excluded.last_healthcheck_ok,"
               "updated_at=excluded.updated_at",
               (self.name, self.pid, self.state,
                self.proc.returncode if self.proc and self.proc.returncode is not None else None,
                self.started_at, self.last_health_at,
                1 if self.last_health_ok else 0, int(time.time())))
        except sqlite3.Error:
            pass


# --------------------------------------------------------------------------
class Supervisor:
    def __init__(self) -> None:
        self.services: dict[str, Service] = {}
        self.refused: dict[str, str] = {}
        self.running = True
        self.started = int(time.time())

    def load(self) -> None:
        names, cmds = watchdog_claims()
        rows = db("SELECT %s FROM supervisor_services WHERE user_visible=1" % ",".join(COLS),
                  fetch=True) or []
        for row in rows:
            svc = Service(row)
            reason = is_claimed(svc.name, svc.cmd, names, cmds)
            if reason:
                # Never start it, never fight the watchdog.
                self.refused[svc.name] = reason
                event(svc.name, "refused", reason)
                try:
                    db("INSERT INTO supervisor_actual(service_name,state,updated_at) "
                       "VALUES(?,?,?) ON CONFLICT(service_name) DO UPDATE SET "
                       "state='refused',updated_at=excluded.updated_at",
                       (svc.name, "refused", int(time.time())))
                except sqlite3.Error:
                    pass
                continue
            self.services[svc.name] = svc
        for name, desired in db("SELECT service_name,desired_state FROM supervisor_desired",
                                fetch=True) or []:
            if name in self.services:
                self.services[name].desired = desired

    async def reconcile(self) -> None:
        for svc in self.services.values():
            if svc.desired == "running":
                await svc.start()

    async def monitor(self) -> None:
        while self.running:
            for svc in list(self.services.values()):
                if svc.desired != "running":
                    continue
                if svc.proc and svc.proc.returncode is not None:
                    event(svc.name, "crash", "exit=%s" % svc.proc.returncode)
                    await asyncio.sleep(svc.backoff)
                    await svc.start()
                elif svc.healthcheck_cmd:
                    await svc.health()
            await asyncio.sleep(10)

    def status(self) -> dict:
        return {
            "refused": self.refused,
            "uptime": int(time.time()) - self.started,
            "services": [
                {"name": s.name, "state": s.state, "pid": s.pid,
                 "desired": s.desired, "health_ok": s.last_health_ok,
                 "started_at": s.started_at, "managed_by": "supervisor"}
                for s in self.services.values()
            ],
        }

    async def handle(self, reader, writer) -> None:
        try:
            while True:
                line = await reader.readline()
                if not line:
                    break
                try:
                    msg = json.loads(line.decode())
                except json.JSONDecodeError:
                    writer.write(b'{"ok":false,"error":"invalid json"}\n')
                    await writer.drain()
                    continue
                resp = await self.command(msg)
                writer.write(json.dumps(resp).encode() + b"\n")
                await writer.drain()
        except (ConnectionResetError, BrokenPipeError):
            pass
        finally:
            writer.close()

    async def command(self, msg: dict) -> dict:
        cmd = msg.get("cmd")
        name = msg.get("service")
        if cmd == "status_all":
            return {"ok": True, "data": self.status()}
        if name in self.refused:
            return {"ok": False, "error": "refused: %s" % self.refused[name]}
        svc = self.services.get(name)
        if svc is None and cmd in ("start", "stop", "restart", "logs", "set_desired"):
            return {"ok": False, "error": "unknown service %r" % name}
        if cmd == "start":
            await svc.start()
        elif cmd == "stop":
            svc.desired = "stopped"
            db("UPDATE supervisor_desired SET desired_state='stopped',updated_at=? "
               "WHERE service_name=?", (int(time.time()), name))
            await svc.stop()
        elif cmd == "restart":
            await svc.stop()
            await asyncio.sleep(svc.backoff)
            await svc.start()
        elif cmd == "set_desired":
            state = msg.get("state", "running")
            svc.desired = state
            db("UPDATE supervisor_desired SET desired_state=?,updated_at=? WHERE service_name=?",
               (state, int(time.time()), name))
            if state == "running":
                await svc.start()
        elif cmd == "logs":
            p = Path(svc.log_file or "/tmp/supervisor_%s.log" % name)
            return {"ok": True, "data": {"logs": p.read_text(errors="replace").splitlines()[-100:]
                                         if p.exists() else ["(no log file)"]}}
        else:
            return {"ok": False, "error": "unknown command %r" % cmd}
        return {"ok": True, "data": {"state": svc.state, "pid": svc.pid,
                                     "desired": svc.desired}}


async def amain() -> None:
    sup = Supervisor()
    sup.load()
    await sup.reconcile()
    if SOCK.exists():
        SOCK.unlink()
    server = await asyncio.start_unix_server(sup.handle, path=SOCK)
    os.chmod(SOCK, 0o600)
    mon = asyncio.create_task(sup.monitor())
    print("devlab_supervisor: %d managed, %d refused, sock=%s"
          % (len(sup.services), len(sup.refused), SOCK), flush=True)
    for n, why in sup.refused.items():
        print("  refused %-24s %s" % (n, why), flush=True)
    try:
        async with server:
            await server.serve_forever()
    finally:
        mon.cancel()


def selftest() -> int:
    names, cmds = watchdog_claims()
    print("watchdog entries claimed:", len(names))
    sup = Supervisor()
    sup.load()
    print("managed by supervisor   :", len(sup.services), list(sup.services))
    print("refused (watchdog owns) :", len(sup.refused))
    for n, why in sup.refused.items():
        print("   refused %-24s %s" % (n, why))
    # guard proof: a service the watchdog owns must be refused
    probe = "whatsapp bridge"
    blocked = is_claimed(probe, "whatsapp serve", names, cmds)
    print("guard probe %r -> %s" % (probe, blocked or "NOT BLOCKED (defect!)"))
    return 0 if blocked else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else asyncio.run(amain()))
