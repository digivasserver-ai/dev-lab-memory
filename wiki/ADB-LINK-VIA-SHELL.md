# Establishing the ADB link from the shell terminal

Runbook for bringing the phone (SM-S721B, `product:r12s`) back onto ADB from
inside this proot, using only shell commands. Built 2026-11-17 from the live
recovery that followed the 12:26Z phone reboot — every command below was run
and VERIFIED that day. The hard truth up front: **the 6-digit pairing code
cannot be obtained from the shell** — it is displayed on the phone screen and
is a user gate. Everything else is shell-doable.

## The four channels (what works when)

| channel | when it works | shell check |
|---|---|---|
| mDNS connect transport (`adb_main.sh`) | phone already paired with THIS proot's key | `/root/adb_main.sh --target` |
| saved endpoint `192.168.1.23:<port>` in `/root/adb_endpoint.txt` | after pairing, until next debug-toggle/port rotation | `adb connect $(cat /root/adb_endpoint.txt)` |
| endpoint receiver `:8399` (proot localhost) | `endpoint_sync.py` up; phone KeepADB POSTs its endpoint here | `curl -s localhost:8399/register/device` |
| pairing port (`adb pair`) | only while the phone's "Pair device with pairing code" dialog is OPEN (~60 s) | `adb mdns services \| grep _adb-tls-pairing` |

## Step 1 — diagnose (no state change)
```
trap '' 36                      # signal 36 kills short-lived children; SIG_IGN is inherited
adb devices -l                  # empty + device in mdns = revoked auth, NOT absent
adb mdns services | grep R5CY63RDARF
/root/adb_main.sh --target 2>&1 # authoritative resolver: pins product:r12s
curl -sS -m 4 localhost:8399/register/device
```
Interpretation (VERIFIED 2026-11-17):
- port in mdns but `adb connect` refused + TCP port open = **authorization revoked** → must re-pair.
- no pairing service in mdns = dialog closed → user must open it.
- endpoint receiver returns `{"ok":true,...}` = the auto-reconnect chain is alive.

## Step 2 — auto-recovery first (no user action needed)
The supervised stack usually heals itself after a reboot. Confirm before doing manual work:
```
/root/loop_watchdog.sh --health    # rc 0 = advancing, rc 1 = stale/dead
/root/loop_watchdog.sh --status    # N/M up
```
`autoconnect.sh` (supervised) reads `/root/adb_endpoint.txt`, reconnects `adb`,
then runs `/root/shizuku_up.sh` (uid-2000 shell / rish). On 2026-11-17 it
reconnected at 12:41Z and raised Shizuku automatically — no manual step.
The Termux-side `~/devlab_keepalive.sh` (outside proot) revives the whole stack
on a 300 s cycle using `proot-distro login --no-kill-on-exit` (F-039b).

## Step 3 — re-pair when authorization is revoked
User opens: **Wireless debugging → Pair device with pairing code**, keeps the
dialog open, and reports the 6-digit code. Then, in one shot:
```
trap '' 36
# discover the CURRENT pairing port (it rotates every dialog open)
PAIR=$(adb mdns services 2>/dev/null | grep _adb-tls-pairing | grep 192.168.1.23 \
       | grep -oE '192\.168\.1\.[0-9]+:[0-9]+' | head -1)
adb pair "$PAIR" 135827          # <-- user's 6-digit code, single-use
adb devices -l                   # expect: product:r12s device
```
Gotchas learned the hard way (all VERIFIED 2026-11-17):
- `adb pair` returning `error: protocol fault (couldn't read status message): Success`
  is the **known ambiguous failure** — verify with `adb devices`, not the message.
- A wrong/expired code, a stale dialog, or a port typo all yield the same
  protocol fault. Re-read the port from mDNS immediately before pairing;
  confirm the code matches the *currently open* dialog (single-use).
- After a successful pair, connect port also rotates. Re-resolve it:
```
CPORT=$(adb mdns services | grep _adb-tls-connect | grep R5CY63RDARF \
        | grep -oE '192\.168\.1\.[0-9]+:[0-9]+' | head -1)
adb connect "$CPORT"
# persist atomically so autoconnect picks it up
tmp=$(mktemp); echo "$CPORT" > "$tmp"; chmod 0644 "$tmp"; mv "$tmp" /root/adb_endpoint.txt
/root/adb_main.sh shell 'id'     # expect uid=2000(shell)
```
- The mDNS device name `adb-R5CY63RDARF-<guid>._adb-tls-connect._tcp` is accepted
  by `adb_main.sh` as a transport; bare serial `R5CY63RDARF` is NOT.

## Step 4 — endpoint receiver (optional, for remote repost)
`endpoint_sync.py` listens on proot `127.0.0.1:8399`; the phone's KeepADB app
posts its active endpoint there. Manual register/clear:
```
curl -sS -X POST -d '192.168.1.23:42837' localhost:8399/register/device
curl -sS -X DELETE localhost:8399/register/device
curl -sS localhost:8399/register/device
```
The endpoint file is the single source of truth; `endpoint_sync.py` exports it
as `ANDROID_SERIAL` so a long-lived session's stale env cannot beat it.

## Never do
- `adb connect` to the *pairing* port (lands `offline`), or hardcode the IP:port —
  it rotates on every wireless-debugging restart.
- Select "any device" or a bare serial — the TV (DVB99OB, 192.168.1.12) shares
  the ADB bus; use `adb_main.sh` (r12s) vs `adb_tv.sh` (DVB99OB).
- Trust `[ -s pidfile ]` for liveness — use `loop_watchdog.sh --health`.

## Evidence
- Live recovery 2026-11-17: `adb pair 192.168.1.23:33073 135827` →
  `Successfully paired ...`, `adb shell id` → `uid=2000(shell)`,
  endpoint `192.168.1.23:42837`, `ro.boot.flash.locked=1`, `verifiedbootstate=green`.
- autoconnect log 12:41Z: reconnected + `shizuku up`.
- F-039b / DEFECT-47: `proot-distro login --kill-on-exit` was the reviver-killer;
  fixed with `--no-kill-on-exit` + detached login in the keepalive.
