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

## Live state 2026-11-29 10:0xZ — the LEGACY 5555 path is what is up, not Wireless debugging

VERIFIED in one batched probe (`/tmp/adb_probe.sh`, `/tmp/adb_probe2.sh`):

| fact | value | how |
|---|---|---|
| identity over the live transport | `serial=R5CY63RDARF`, `device=r12s`, `model=SM-S721B` | `adb -s emulator-5554 shell getprop` |
| the `emulator-5554` transport | **NOT USB** — it is adbd on this phone's own `:5555`, discovered by adb's emulator-port scan. Proof: `get-devpath` → `unknown` (a USB transport returns `usb:1-1`), `emu avd name` → `could not connect to TCP port 5554`, `ro.kernel.qemu=0`, `ro.hardware=s5e9945`, and the adb server (pid 20757, uid 10386) holds **no** `/dev/bus/usb` fd | `get-devpath`; `emu avd name`; `getprop`; `/proc/<pid>/fd` |
| physical USB gadget (separate fact) | `sys.usb.state=rndis,adb` — the phone's own device-role configuration, unrelated to the transport name | `getprop sys.usb.state` |
| legacy TCP ADB | **listening**: `service.adb.tcp.port=5555`, `persist.adb.tcp.port=` empty | `getprop` |
| modern Wireless debugging | **OFF**: `settings get global adb_wifi_enabled` → `0` (`adb_enabled` → `1`) | `settings get` |
| phone wlan0 | `192.168.1.60/24` | `ip -4 addr show wlan0` |
| mDNS | `adb-R5CY63RDARF-AZMGra _adb._tcp 192.168.1.60:5555` (legacy name; no `_adb-tls-*`) | `adb mdns services` |
| wireless connect test | `adb connect 192.168.1.60:5555` → `connected`, `adb shell id` → `uid=2000(shell)` | run, then `adb disconnect` to restore state |
| endpoint receiver | `{"ok":true,"endpoint":null,"state":"none"}`; `endpoint_sync.py` alive (pid 21324, port 8399) | `curl :8399/register/device` |
| KeepADB | installed: `de.hohnepeople.keepadb` | `pm list packages` |
| watchdog | `--health` rc=0, advanced 21 s ago, writer pid alive | `loop_watchdog.sh --health` |

Interpretation, split by confidence:
- VERIFIED: a wireless ADB shell is reachable **now** on `192.168.1.60:5555` with the
  already-authorised proot key — no pairing code needed, because this is the legacy
  `adb tcpip 5555` mode, not Android 11+ Wireless debugging.
- VERIFIED: `adb_wifi_enabled=0`, so the modern path (random port, `_adb-tls-pairing`,
  6-digit code) is **not** the one carrying traffic; its mDNS services are absent.
- INFERENCE, not proven: the endpoint receiver is empty because it tracks the modern
  Wireless-debugging endpoint (which does not exist while `adb_wifi_enabled=0`), and
  KeepADB has nothing new to POST. KeepADB's exact reporting rule was not decompiled.
- OPEN: `persist.adb.tcp.port` is empty, so the 5555 listener is runtime state
  (`service.adb.tcp.port`); it is **not** proven to survive a reboot. KeepADB is the
  likely re-armer, not verified.

Operational traps this exposed:
- With **both** transports up (self-loop `emulator-5554` + wireless `192.168.1.60:5555`), a bare
  `adb` command fails with "more than one device/emulator". Use `/root/adb_main.sh` or `-s`;
  `adb_main.sh` picks the first matching `product:r12s` line, and both are the same phone.
- **Correction to older docs**: `emulator-5554` is not a USB transport. The name is adb's
  emulator-port convention applied to `adbd` listening on `*:5555` (`service.adb.tcp.port=5555`).
  The same error was already corrected in `wiki/SESSION-FINDINGS-2026-11-27.md:7`; the stale
  label survives in `USB-ADB-AND-WORK-PROFILE.md`, `USB-INDEX.md` and `PLAYBOOK.md` (now
  annotated). A real USB transport would show a `usb:` field and a real serial.
- Port 5555 is reachable from the whole LAN. It is still RSA-key authenticated (the test
  only worked because this proot's key is already authorised), but it is an exposure
  surface worth knowing about — `settings` cannot turn it off; `adb usb`/`adb tcpip` are
  state-changing and go through `devscope`.
- `adb connect` itself is a client-side transport action; it was disconnected after the
  test so the device state is exactly as found.
