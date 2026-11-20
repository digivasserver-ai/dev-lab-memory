#!/usr/bin/env python3
"""kazang_flow_recorder.py - record which network endpoints the Kazang app touches, live.

WHY: the app's URL *paths* are not observable from a non-root phone (TLS, no CA in the
system store, no Frida). What IS observable from `adb shell` (uid 2000) is the kernel
connection table, including the owning uid - so we can watch exactly when
`net.kazang.phoenix` (uid 10430) opens a connection, to which address and port, and for
how long. Paired with the operator navigating the app, that turns "which screen causes
which call" into evidence; it does not reveal the path, and it does not pretend to.

Wrong-tool warning: `ss -tn` on this device returns one ESTAB row and then
"netlink socket: Permission denied", so this reads /proc/net/tcp{,6} instead.

Signal 36: SIG_IGN is expected to be inherited from the wrapper shell; every spawn here
is one adb call per cycle, deliberately batched into a single shell command so the
exposure is cycles, not commands.

Usage:
  kazang_flow_recorder.py --uid 10430 --seconds 900 [--interval 4] [--out /tmp/x.jsonl]
  kazang_flow_recorder.py --stop          # create the stop file
"""
import argparse
import json
import os
import subprocess
import sys
import time

ADB = "/root/adb_main.sh"
STOP_FILE = "/tmp/kazang_flow.stop"
TCP_DUMP = "cat /proc/net/tcp /proc/net/tcp6 2>/dev/null"


def hex_to_addr(h: str) -> str:
    """Decode /proc/net/tcp address form. v4 is little-endian 32-bit; v6 is 4x32-bit words."""
    if len(h) == 8:
        b = bytes.fromhex(h)
        return ".".join(str(x) for x in reversed(b))
    if len(h) == 32:
        words = [bytes.fromhex(h[i:i + 8]) for i in range(0, 32, 8)]
        raw = b"".join(bytes(reversed(w)) for w in words)
        if raw[:12] == b"\x00" * 10 + b"\xff\xff":
            return ".".join(str(x) for x in raw[12:])
        groups = [raw[i:i + 2].hex() for i in range(0, 16, 2)]
        return ":".join(groups)
    return h


def snapshot(uid: int):
    """One adb round-trip -> set of (remote_ip, remote_port, state) owned by uid."""
    p = subprocess.run([ADB, "shell", TCP_DUMP], capture_output=True, text=True, timeout=30)
    out = set()
    for line in p.stdout.splitlines():
        f = line.split()
        if len(f) < 10 or not f[0].endswith(":"):
            continue
        try:
            _sl, local, remote, st, _txrx, _tr, _retr, row_uid = f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7]
            if int(row_uid) != uid:
                continue
            rip, rport = remote.split(":")
            out.add((hex_to_addr(rip), int(rport, 16), st))
        except (ValueError, IndexError):
            continue
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--uid", type=int, required=False, default=10430)
    ap.add_argument("--seconds", type=int, default=900)
    ap.add_argument("--interval", type=float, default=4.0)
    ap.add_argument("--out", default="")
    ap.add_argument("--stop", action="store_true")
    a = ap.parse_args()

    if a.stop:
        open(STOP_FILE, "w").close()
        print(f"stop file written: {STOP_FILE}")
        return 0

    out_path = a.out or f"/tmp/kazang_flow_{time.strftime('%Y%m%d_%H%M%S')}.jsonl"
    if os.path.exists(STOP_FILE):
        os.unlink(STOP_FILE)

    start = time.time()
    prev = None
    n_cycles = 0
    n_events = 0
    print(f"recording uid={a.uid} every {a.interval}s for {a.seconds}s -> {out_path}")
    print(f"stop early with: {sys.argv[0]} --stop\n")

    with open(out_path, "a", buffering=1) as fh:
        fh.write(json.dumps({"event": "start", "uid": a.uid, "ts": time.time()}) + "\n")
        while time.time() - start < a.seconds:
            if os.path.exists(STOP_FILE):
                break
            try:
                cur = snapshot(a.uid)
            except subprocess.TimeoutExpired:
                print("  adb timeout - skipping cycle (INCONCLUSIVE, not empty)")
                time.sleep(a.interval)
                continue
            n_cycles += 1
            ts = round(time.time(), 3)
            if prev is not None:
                for ip, port, st in cur - prev:
                    n_events += 1
                    fh.write(json.dumps({"event": "connect", "ts": ts, "remote": ip, "port": port, "state": st}) + "\n")
                    print(f"  + {ip}:{port}  state={st}")
                for ip, port, st in prev - cur:
                    fh.write(json.dumps({"event": "close", "ts": ts, "remote": ip, "port": port, "state": st}) + "\n")
                    print(f"  - {ip}:{port}")
            prev = cur
            time.sleep(a.interval)
        fh.write(json.dumps({"event": "end", "ts": time.time(), "cycles": n_cycles, "events": n_events}) + "\n")

    print(f"\ndone: {n_cycles} cycles, {n_events} connection events -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
