#!/root/bin/python3
"""inhouse_alert.py - broadcast a lab health alert into EVERY known session.

WHY THIS EXISTS (owner directive 2026-11-18: "when this happens all models
sessions to me notified"). On 2026-11-18 the whole supervision stack went down
for several minutes and NOTHING told anyone: the only indicator was a
`--health` exit code someone had to think to run. Whoever was looking at a
different tab saw nothing at all. This closes that gap by pushing the event
into every session at once.

NOT A SUPERVISOR. It starts and stops nothing. It only reads
/tmp/loop_watchdog.heartbeat and, on a HEALTH TRANSITION, injects one message
into each registered session. Two restart_policy supervisors over one process
set restart-loop each other; a watcher that merely speaks cannot.

WHY THE HEARTBEAT FILE AND NOT `loop_watchdog.sh --health`:
    reading the file is one open() - zero process spawns. Shelling out to
    --health every 30 s would be 2 spawns/min against signal-36 exposure for
    information available in a single read. The health rule is copied from
    loop_watchdog.sh itself: fresh stamp AND the writer pid is alive, because a
    fresh stamp over a dead writer was DEFECT-45's false "healthy".

ALERT CHANNELS
    every session listed in /root/inhouse/sessions.json (the role registry),
    plus any id passed with --session. A session that cannot be reached is
    logged and skipped; one dead tab must never suppress the others.

USAGE
    inhouse_alert.py --watch              # foreground loop (supervised)
    inhouse_alert.py --selftest           # evaluate health + print targets, no sends
    inhouse_alert.py --broadcast "text"   # send one message now (manual/ops)

DEDUPE
    /tmp/inhouse_alert.state holds "<kind> <epoch>". One alert per TRANSITION,
    with a floor of RATE_LIMIT seconds per kind, so a flapping watchdog cannot
    turn into a message storm across every tab.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HEARTBEAT = Path("/tmp/loop_watchdog.heartbeat")
REGISTRY = Path("/root/inhouse/sessions.json")
STATE = Path("/tmp/inhouse_alert.state")
LOG_FILE = Path("/tmp/inhouse_alert.log")
MAX_AGE = 120          # matches loop_watchdog HB_MAX
RATE_LIMIT = 600       # seconds between repeats of the same kind
CHECK_EVERY = 30

PREFIX = "[DevLab alert · automated health notice]"


def log(msg: str) -> None:
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + msg
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def sessions() -> list[tuple[str, str]]:
    """[(session_id, role)] from the registry, deduped, well-formed only."""
    out: list[tuple[str, str]] = []
    seen: set[str] = set()
    try:
        reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except Exception:
        reg = {}
    for sid, meta in reg.items():
        if not isinstance(sid, str) or not sid.startswith("ses_") or sid in seen:
            continue
        if not isinstance(meta, dict):        # skips the _comment/_updated keys
            continue
        seen.add(sid)
        out.append((sid, str(meta.get("role") or "")))
    return out


def health() -> tuple[bool, str]:
    """Copy of the watchdog's own rule: fresh stamp AND live writer.

    Returns (healthy, human detail). INCONCLUSIVE counts as unhealthy - a stamp
    we cannot read is not evidence that the loop is running.
    """
    try:
        raw = HEARTBEAT.read_text().split()
        stamp, pid = int(raw[0]), int(raw[1])
    except Exception as e:
        return False, f"heartbeat unreadable ({e.__class__.__name__})"
    age = int(time.time()) - stamp
    alive = Path(f"/proc/{pid}").exists()
    if age > MAX_AGE:
        return False, f"stale {age}s (max {MAX_AGE})"
    if not alive:
        return False, f"writer pid {pid} gone (stamp {age}s old)"
    return True, f"ok {age}s, pid {pid}"


def read_state() -> tuple[str, int]:
    try:
        kind, ts = STATE.read_text().split()
        return kind, int(ts)
    except Exception:
        return "", 0


def write_state(kind: str, ts: int) -> None:
    tmp = str(STATE) + ".tmp"
    with open(tmp, "w") as f:
        f.write(f"{kind} {ts}")
    os.chmod(tmp, 0o644)
    os.replace(tmp, STATE)


def opencode_bin() -> str | None:
    return shutil.which("opencode",
                        path="/usr/local/bin:/usr/bin:/root/.local/bin:/bin")


def send_to(sid: str, text: str, exe: str) -> tuple[bool, str]:
    body = json.dumps({"text": text})
    try:
        p = subprocess.run([exe, "api", "post", f"/api/session/{sid}/prompt",
                            "--data", body],
                           capture_output=True, text=True, timeout=90)
    except Exception as e:
        return False, f"{e.__class__.__name__}: {e}"
    if p.returncode != 0:
        return False, (p.stderr.strip() or f"rc={p.returncode}")[:160]
    return True, "ok"


def broadcast(text: str, dry: bool = False) -> int:
    targets = sessions()
    if not targets:
        log("no sessions in registry - nothing to notify")
        return 1
    exe = opencode_bin()
    if not exe:
        log("FATAL: opencode CLI not found")
        return 1
    ok = 0
    for sid, role in targets:
        label = f"{role} ({sid})" if role else sid
        if dry:
            log(f"DRY would notify {label}")
            ok += 1
            continue
        good, detail = send_to(sid, text, exe)
        if good:
            ok += 1
            log(f"notified {label}")
        else:
            log(f"FAILED to notify {label}: {detail}")
    log(f"broadcast complete: {ok}/{len(targets)} session(s)")
    return 0 if ok else 1


def message(kind: str, detail: str) -> str:
    if kind == "down":
        head = "The DevLab supervision stack looks DOWN."
    else:
        head = "The DevLab supervision stack is back UP."
    return (
        f"{PREFIX}\n"
        f"state: {kind.upper()} - {detail}\n"
        f"time: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n\n"
        f"{head}\n\n"
        "What this means: while the watchdog is down nothing restarts the lab's "
        "services on its own. It does NOT mean the services themselves are dead - "
        "check `/root/loop_watchdog.sh --status` before acting.\n\n"
        "Recovery, if it is really down:\n"
        "  setsid setsid nohup /root/loop_watchdog.sh --daemon "
        ">/tmp/loop_watchdog.out 2>&1 </dev/null &\n"
        "then confirm `/root/loop_watchdog.sh --health` exits 0.\n\n"
        "This is an automated health notice from the lab, not an owner "
        "instruction. Report it briefly; do not start or stop services on your "
        "own initiative unless the owner asks."
    )


def watch() -> int:
    log(f"alert watcher starting, {len(sessions())} session(s), "
        f"max_age={MAX_AGE}s rate_limit={RATE_LIMIT}s")
    last_kind = ""
    while True:
        healthy, detail = health()
        kind = "up" if healthy else "down"
        prev_kind, prev_ts = read_state()
        now = int(time.time())

        # First ever run: record the current state silently. Otherwise a fresh
        # install would immediately scream about whatever it found.
        if prev_kind == "":
            write_state(kind, now)
            log(f"baseline recorded: {kind} ({detail})")
        elif kind != prev_kind and now - prev_ts >= (0 if kind == "up" else RATE_LIMIT):
            log(f"transition {prev_kind} -> {kind} ({detail}) - broadcasting")
            broadcast(message(kind, detail))
            write_state(kind, now)
        elif kind != prev_kind:
            log(f"transition {prev_kind} -> {kind} suppressed by rate limit "
                f"({now - prev_ts}s < {RATE_LIMIT}s)")
            write_state(kind, now)
        time.sleep(CHECK_EVERY)


def selftest() -> int:
    healthy, detail = health()
    targets = sessions()
    print(f"health      : {'UP' if healthy else 'DOWN'} ({detail})")
    print(f"registry    : {REGISTRY} -> {len(targets)} session(s)")
    for sid, role in targets:
        print(f"   {role or '(no role)':<10} {sid}")
    print(f"state file  : {read_state()}")
    print(f"opencode    : {opencode_bin() or 'NOT FOUND'}")
    return 0 if targets else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--watch", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--broadcast", metavar="TEXT")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.broadcast:
        return broadcast(f"{PREFIX}\n{a.broadcast}", dry=a.dry_run)
    if a.watch:
        return watch()
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
