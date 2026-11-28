# The "Python + MCP mode + short port in a loop" ADB workaround — reconstructed 2026-11-28

**Status: RECORDED / UNVERIFIED.** This is a reconstruction of the owner's own recollection, not a
proven runbook. The originating handoff explicitly marks the two key steps as never verified.

## Where the memory came from

Owner's exact words (current build session `ses_de1e86cfeffealKkRqvoqbJVkI`, raw DB
`session_message.seq=8435`):

> "but we have a workaround iv done it twice i cant remember the approtch but i do remember
> python and mpc mode and there is a short opening on port that runs in loop"

The original attempt is in the 2026-11-27 greeting session `ses_de4d24c04ffedI2JErgazI23Iw`:
- `seq=1446` "attached is a old galaxy tab a5 i think but screen is damaged its connected via usb"
- `seq=1499` "try that python bridge approatch"
- `seq=1562` "try the window fade shell push"
- `seq=1605` "must be a way you mentiond a listener. the adb port runs in sequens"
- `seq=2160` "the urovo 9100 snapdragon exo python bridge"

The durable handoff `INBOX.md:1459-1462` lists three named items: **"Connect device via ADB
(urovo with damaged screen, Redmi 3ROM on storage)"**, **"Python bridge approach for ADB"**,
**"Window fade shell push"**, **"ADB port runs in sequence"**. Its honest open threads
(`INBOX.md:1478-1479`): **"Python bridge approach for ADB not verified"** and
**"Window fade shell push not tested"**.

In the owner's vocabulary "mpc" consistently means **MCP** (e.g. "kazang mpc", "google workspace
mpc"), so "mpc mode" = MCP-over-socket mode, not a music player or MTP.

## The three pieces

1. **Python socket bridge ("MCP mode")** — `/root/pybridge.py`, stdlib-only, `signal.signal(36,
   SIG_IGN)` at line 18. It pipes two sockets bidirectionally (TCP↔TCP, TCP↔Unix, Unix↔Unix).
   The documented use at line 7 is exactly the MCP case: `pybridge 5038 unix:/…/mcp.sock`
   re-exposes a Unix MCP socket on TCP. This is the `socat` replacement the lab already recorded
   in `wiki/DEVICE-CONTROL-MCP.md` / `wiki/TERMUX-AI-RE.md` — it bridges an Android-side adb
   server or MCP socket to the proot, which cannot read `/dev/bus/usb` itself.
   **VERIFIED 2026-11-28:** `python3 /root/pybridge.py selftest` → `selftest PASS —
   tcp->bridge->echo round trip: hello-bridge`, rc=0.

2. **Listener + "port runs in sequence"** — `/root/endpoint_sync.py` (HTTP receiver on
   `127.0.0.1:8399`, `PORT = … "8399"` at line 24) accepts `POST /register/device` with an
   `IP:port` and writes the single source of truth `/root/adb_endpoint.txt`. `/root/autoconnect.sh`
   runs `while :` and calls `adb connect "$ep"` on that endpoint roughly every 60 s
   (`:19-45`). That is the loop that catches a **rotating / short-lived wireless-debugging port**
   — `persist.adb.tcp.port` is unwritable as shell uid 2000 (`wiki/PENDING-CONTRIBUTIONS-QUEUE.md:92-98`),
   so the port cannot be pinned and must be re-caught.

3. **"Window fade shell push"** — interpreted as removing UI animation/fade via `adb shell
   settings put global` so a damaged-screen device can be driven blind by shell. Live values on
   the lab phone 2026-11-28: `window_animation_scale=0.5`, `transition_animation_scale=0`,
   `animator_duration_scale=0.5`. **RECORDED, not tested** — do not present as proven.

## Hard limits (do not overclaim)

- A thorough search of the lab record found **no script implementing a timed, briefly-opened port
  in a loop**. The listeners above are **persistent**, not short-lived. The "short opening" is the
  pairing/wireless-debug window: the pairing port is open only while the pairing dialog is up
  (~60 s, `wiki/ADB-LINK-VIA-SHELL.md:17`), and the 6-digit code cannot be obtained from the shell.
- `/root/pg_listen/MPC-MEMORY-LOOP.md` matches the word "mpc" but is a Postgres LISTEN→memory
  hook, documentation only — never exercised (`archive/INBOX-2026-11.md:442`). Unrelated.
- `/root/lan_poke.sh` has a "short TCP port probe" in one Python process but is a LAN scanner,
  not an ADB enabler.
- **Correction 2026-11-28:** `192.168.1.12:5555` is the **Changhong AI PONT TV**
  (`G99GLO0CHOD00138042`, `/root/adb_tv.sh`), **not** the second phone. An earlier `adb connect`
  attempt was aimed at the TV, not at the screenless phone.

## Why this does not unblock the second phone

All three pieces need an endpoint that already exists — an ADB-reachable device, a shell on the
device, or an MCP socket. The second phone has **no working display** (owner-confirmed), only
**MTP + CDC ACM** USB interfaces (no ADB interface), no on-device agent, and no reachable
wireless-debugging port. A bridge cannot bridge a socket that was never opened. Do not repeat UI
or pairing instructions for that device, and do not use unlock/fastboot/flash as a workaround
(destructive, out of scope). See `wiki/USB-INDEX.md:71` for the recorded blocker.
