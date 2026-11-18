#!/root/venvs/devlab-tui/bin/python
"""devlab_tui.py - 4-tab dev-lab console: Launch | Build | Plan | Sales.

TWO SOURCES, TWO AUTHORITIES
    watchdog services : owned and restarted by loop_watchdog.sh. Shown here for
                        visibility only and marked read-only. Stopping one from
                        the TUI would just be undone by the watchdog 30 s later,
                        and fighting it is how you get restart storms.
    supervisor services: owned by devlab_supervisor.py. Controllable, because
                        that daemon is the only thing managing them.

SIGNAL 36
    One /proc walk per refresh. No pgrep-per-service, no subprocesses, so a
    refresh costs zero spawns (exposure is spawn COUNT, not duration).

USAGE
    devlab_tui.py                  TUI, opens on Launch
    devlab_tui.py --tab sales      TUI on a given tab
    devlab_tui.py --check          one snapshot as text, no TTY needed
"""
from __future__ import annotations

import json
import os
import re
import signal
import socket
import sys
import time
from pathlib import Path

try:
    signal.signal(signal.SIGRTMIN + 2, signal.SIG_IGN)
except (ValueError, OSError):  # pragma: no cover
    pass

WATCHDOG = Path("/root/loop_watchdog.sh")
HEARTBEAT = Path("/tmp/loop_watchdog.heartbeat")
SOCK = "/tmp/devlab-supervisor.sock"
REPO = Path("/root/dev-lab-memory")
HB_MAX = 120
SELF = os.getpid()

# tag -> tab
TABS = ("launch", "build", "plan", "sales")
TAG_TAB = {
    "autoconnect": "launch", "devlab_watch": "launch",
    "android_settings_sync": "launch", "conn_health": "launch",
    "inbox_watch": "launch",
    "webhook_runner": "build", "endpoint_sync": "build",
    "inhouse_relay": "build", "inhouse_feed": "build",
    "openclaw_gw": "build", "apkvision_mail_watch": "build",
    "map_storage_loop": "plan", "ai_memory_layer_v2": "plan",
    "hc_loop": "plan", "token_watchdog_loop": "plan", "relay_watch": "plan",
    "whatsapp_bridge": "sales", "whatsapp_feed": "sales",
    "salesbot": "sales", "sales_desk": "sales",
    "tailscale": "sales", "nostr_bus": "sales",
}


def services() -> list[dict]:
    text = WATCHDOG.read_text(errors="replace")
    m = re.search(r"SVC_TABLE=\((.*?)\n\)", text, re.S)
    out = []
    if not m:
        return out
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line.startswith('"'):
            continue
        p = line.strip('"').split("|")
        if len(p) < 5:
            continue
        out.append({"name": p[0], "pattern": p[1], "tag": p[3],
                    "interval": p[4], "tab": TAG_TAB.get(p[3], "plan")})
    return out


def procs() -> list[tuple[int, str]]:
    out = []
    for e in os.scandir("/proc"):
        if not e.name.isdigit() or int(e.name) == SELF:
            continue
        try:
            raw = Path("/proc/%s/cmdline" % e.name).read_bytes()
        except OSError:
            continue
        if raw:
            cmd = raw.replace(b"\0", b" ").decode("utf-8", "replace").strip()
            if cmd:
                out.append((int(e.name), cmd))
    return out


def supervisor_state() -> dict:
    """Query the supervisor socket if it is up. Never raises."""
    try:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(1.0)
        s.connect(SOCK)
        s.sendall(b'{"cmd":"status_all"}\n')
        buf = b""
        while not buf.endswith(b"\n"):
            chunk = s.recv(65536)
            if not chunk:
                break
            buf += chunk
        s.close()
        return json.loads(buf.decode())
    except Exception:
        return {}


def snapshot() -> dict:
    svcs = services()
    ps = procs()
    sup = supervisor_state()
    managed = {x["name"]: x for x in sup.get("data", {}).get("services", [])}
    rows = []
    for s in svcs:
        pat = re.compile(s["pattern"])
        hit = next((pid for pid, cmd in ps if pat.search(cmd)), None)
        rows.append({**s, "pid": hit, "up": bool(hit), "owner": "watchdog"})
    for name, x in managed.items():
        rows.append({"name": name, "tag": "supervisor", "interval": "-",
                     "tab": "build", "pid": x.get("pid"), "up": x.get("state") == "running",
                     "owner": "supervisor", "desired": x.get("desired")})
    hb = {"age": None, "pid": None, "ok": False}
    try:
        stamp, pid = HEARTBEAT.read_text().split()
        hb = {"age": int(time.time()) - int(stamp), "pid": int(pid),
              "ok": (int(time.time()) - int(stamp)) <= HB_MAX and Path("/proc/%s" % pid).exists()}
    except Exception:
        pass
    return {"rows": rows, "hb": hb, "refused": sup.get("data", {}).get("refused", {})}


def check() -> int:
    snap = snapshot()
    rows = snap["rows"]
    up = sum(1 for r in rows if r["up"])
    print("devlab TUI - 4-tab snapshot")
    for tab in TABS:
        sel = [r for r in rows if r["tab"] == tab]
        print("\n[%s]  %d/%d up" % (tab.upper(), sum(1 for r in sel if r["up"]), len(sel)))
        for r in sel:
            print("   %-4s %-24s pid=%-6s owner=%s"
                  % ("up" if r["up"] else "DOWN", r["name"], r["pid"] or "-", r["owner"]))
    print("\ntotal      : %d/%d up" % (up, len(rows)))
    print("heartbeat  : age=%ss ok=%s" % (snap["hb"]["age"], snap["hb"]["ok"]))
    print("supervisor : %s" % ("up" if Path(SOCK).exists() else "not running (watchdog-only mode)"))
    if snap["refused"]:
        print("refused    : %s" % ", ".join(snap["refused"]))
    return 0 if up == len(rows) else 1


def tui(start_tab: str = "launch") -> int:
    from textual.app import App, ComposeResult
    from textual.widgets import DataTable, Footer, Header, Static, TabbedContent, TabPane

    class DevLab(App):
        TITLE = "devlab"
        SUB_TITLE = "watchdog rows are read-only"
        CSS = "#facts {height:3;padding:0 1} DataTable {height:1fr}"
        BINDINGS = [("q", "quit", "quit"), ("R", "refresh_now", "refresh")]

        def compose(self) -> ComposeResult:
            yield Header()
            yield Static(id="facts")
            with TabbedContent(initial=start_tab):
                for tab in TABS:
                    with TabPane(tab.capitalize(), id=tab):
                        yield DataTable(id="t_" + tab, zebra_stripes=True)
            yield Footer()

        def on_mount(self) -> None:
            for tab in TABS:
                self.query_one("#t_" + tab, DataTable).add_columns(
                    "service", "state", "pid", "owner", "interval")
            self.refresh_now()
            self.set_interval(5.0, self.refresh_now)

        def action_refresh_now(self) -> None:
            self.refresh_now()

        def refresh_now(self) -> None:
            try:
                snap = snapshot()
            except Exception as exc:
                self.query_one("#facts", Static).update("collect error: %s" % exc)
                return
            rows, hb = snap["rows"], snap["hb"]
            up = sum(1 for r in rows if r["up"])
            self.query_one("#facts", Static).update(
                "%d/%d up   heartbeat %ss %s   supervisor %s"
                % (up, len(rows), hb["age"], "OK" if hb["ok"] else "STALE/DEAD",
                   "up" if Path(SOCK).exists() else "watchdog-only"))
            for tab in TABS:
                t = self.query_one("#t_" + tab, DataTable)
                t.clear()
                for r in rows:
                    if r["tab"] != tab:
                        continue
                    t.add_row(r["name"], "up" if r["up"] else "[red]DOWN[/red]",
                              str(r["pid"] or "-"), r["owner"], r["interval"])

    DevLab().run()
    return 0


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(check())
    tab = "launch"
    if "--tab" in sys.argv:
        i = sys.argv.index("--tab")
        if i + 1 < len(sys.argv) and sys.argv[i + 1] in TABS:
            tab = sys.argv[i + 1]
    sys.exit(tui(tab))
