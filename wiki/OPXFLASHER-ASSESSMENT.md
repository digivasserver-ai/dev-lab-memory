# OPxFlasher — third-party repo assessment (2026-11-28)

**VERIFIED** by clone + local commands. Source: https://github.com/ox1d3x3/OPxFlasher.git
Clone: `/root/OPxFlasher` (shallow, HEAD `8345a15bb67b36e60a253ac4a05dd59c19e36933`,
commit date 2026-11-28, message "Flash: stop when the PC's fastboot asks for fetch; replace platform-tools").

## What it is

- Python 3.10+ AIO backup / ROM verification / flashing / rescue tool for **OnePlus / OPPO**
  devices. Version **0.7.0**, licence **GPL-3.0-or-later** (`pyproject.toml`, LICENSE).
- CLI `opx`, GUI `opxflasher` (PySide6-Essentials), optional `zstandard`, 39 test files,
  CI on Windows/Linux/macOS. 167 non-git files. Release AppImages are x86-64; macOS/any OS use pipx.
- Notable features claimed in README: fail-closed preflight (device/variant, known-bad firmware,
  AVB + Qualcomm anti-rollback, partition sizes), hash verification on phone **and** PC with a
  re-check immediately before write, resumable flash journal, `userdata`/identity partitions never
  backed up or flashed, root assistant (Magisk/KernelSU/APatch), reversible per-user debloat,
  and an MCP server for AI-assisted debloat.

## Lab fit — VERIFIED

| question | result | evidence |
|---|---|---|
| Does it support the lab phone (SM-S721B, Samsung/Exynos)? | **NO** | `opx profile list` shows only `oneplus-13`, `oneplus-13t`, `oneplus-15`, `oplus-generic` (OPPO/OnePlus); no Samsung profile |
| Does the CLI start in this proot? | **YES** | `PYTHONPATH=src /root/bin/python3 -m opx --help` rc=0; `opx about` reports Python 3.10.21 / Linux aarch64 proot |
| Does the GUI start here? | **NO (not installed)** | PySide6 absent from `/root/bin/python3`; the release AppImage is linux-x86_64, wrong arch |
| Are all optional deps present? | **NO** | `pyserial` absent (used only for 9008/EDL read-only identify); `pytest` absent, so the 39-file suite was **not run** |
| Is flashing a Samsung phone just a JSON profile? | **NO** | `docs/ADDING_A_DEVICE.md` requires `inherits: oplus-generic` (OPlus backup lists, never-flash list, Qualcomm flash routing); Samsung would need a new backend, not a profile |
| Root needed for backups? | **YES** (per README) | README quick start: backups/partition reads need root or custom recovery; lab root managers are installed but inert (MEMORY-CORE F-044) |

## Reusable patterns (design review, not copied code)

1. **Fail-closed preflight**: if a check cannot confirm safety, stop and name the reason — no guess when a phone stops answering.
2. **Double hash + last-moment recheck**: hash on device and on host, then re-verify the exact image immediately before writing it.
3. **Never-flash list**: identity/calibration/userdata partitions excluded by policy, not by convention; user profiles may add to the list but never remove from it.
4. **MCP act-gate shape** (`src/opx/mcp_server.py`): read-only tool annotations, preview → apply with a 15-minute preview expiry, `destructiveHint` on the apply call, protected apps that cannot be removed, and an explicit "no flashing, wiping or rebooting from MCP" boundary. Comparable to this lab's observe/act gating in `device_control_mcp.py`.

## Decision

**Reference-only.** Do not run `flash`, `unlock`, `root`, `apps debloat`, or `restore-rom` against the lab phone: it is an unsupported device and those actions are destructive. No code was borrowed (GPL-3.0-or-later obligations would attach). No contribution was made. This is a *RECORDED* assessment of upstream claims plus *VERIFIED* local CLI/profile facts; upstream flash-safety behaviour was not exercised.

## Read-only device intake (for the planned device test)

Tool: `/root/bin/python3 /root/devspace/scripts/android_device_intake.py` — resolves any online
`device` adb transport generically, batches getprops into **one** `adb shell` call (F-010), writes
an atomic JSON to `/root/artifacts/device-intake/intake-<UTC>.json`, and prints an implementation
verdict. It never writes to the phone and never uses flash/unlock/debloat commands.

Baseline **VERIFIED** 2026-11-28T21:40Z with the lab phone already connected: transport
`emulator-5554` (the rotating wireless endpoint was `offline`), device `samsung SM-S721B / r12s /
Android 17 SDK 37`, shell identity `uid=2000(shell)` — no adb root — verdict **NON-OPlus: needs a
new backend, not just a JSON profile**. Artifact:
`/root/artifacts/device-intake/intake-20261128T214019Z.json`.

When a new device is connected, rerun the tool first. If the verdict is OPlus-family, the next step
is a JSON profile validated by `opx profile check` before any flash path; if it is NON-OPlus, stop
and scope the backend work — do not improvise a profile against an inheritance that assumes OPlus.

## Reproduce

```sh
git clone --depth 1 https://github.com/ox1d3x3/OPxFlasher.git /root/OPxFlasher
cd /root/OPxFlasher
PYTHONPATH=src /root/bin/python3 -m opx about
PYTHONPATH=src /root/bin/python3 -m opx profile list
PYTHONPATH=src /root/bin/python3 -m opx --help
git -C /root/OPxFlasher log -1 --format='%H %ad %s' --date=short
```
