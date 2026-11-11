# Reading the phone's sensors from this proot

VERIFIED 2026-11-11 against `/root/adb_main.sh` (device `192.168.1.23:43665`).

## What is actually on the board

`dumpsys sensorservice` reports **35 h/w sensors, 35 running**. The raw silicon:

| sensor | part | rate | note |
|---|---|---|---|
| accelerometer / gyroscope | ST **LSM6DSVTR** | 6.25-500 Hz | FIFO 3000 events, non-wakeup |
| magnetometer (+ uncalibrated) | Asahi Kasei **AK09918C** | 3.12-125 Hz | FIFO 600 |
| barometer | Bosch **BMP580** | 0.78-12.5 Hz | FIFO 300 |
| light / CCT / IR / auto-brightness | AMS **TCS3701** | 5 Hz (on-change) | no batching |
| significant motion, step counter/detector, tilt, pick-up, device orientation, flip cover, hover proximity, call gesture, wake-up motion, LED cover, SARC(SBM), sequential step, VDIS gyro, SuperSteady gyro | Samsung sensorhub | up to 125 Hz | custom types `0x1000x`, need `com.samsung.permission.SSENSOR`; the two gyros advertise ashmem shared memory |

Threshold sensors that only exist as Android types: `step_detector` and `step_counter` both
require `android.permission.ACTIVITY_RECOGNITION`.

## The four routes, and which of them actually work

| route | verdict | evidence |
|---|---|---|
| `dumpsys sensorservice` | **works** - inventory, per-sensor rate, and the live client list | `Total 35 h/w sensors`, `Client Listeners (18 registered)` |
| sysfs `/sys/class/sensors/*/` | **partial** - accelerometer `raw_data` readable by the shell uid; light/magnetometer nodes are SELinux-denied | `cat .../accelerometer_sensor/raw_data` -> `523,968,3908`; `cat .../light_sensor/lux` -> `Permission denied` |
| `cmd sensorservice` | **nothing** - the service exposes no subcommands | `cmd sensorservice` returns an empty body |
| Termux:API (`com.termux.api` installed) | **unusable from proot** - no `/data/data/com.termux` in this rootfs, so no `termux-sensor` binary; the broadcast is accepted (`Broadcast completed: result=0`) but there is no result channel without a PendingIntent | see above |

`settings get global sensor_privacy` = `null`, and `dumpsys sensor_privacy` contains only
`storage_implementation=...` - no runtime toggle state to read.

## The phenomenon: sysfs is a 0.25 Hz keyhole on a 500 Hz sensor

80 samples at 0.25 s over 20 s produced only **6 distinct values**, each persisting
2.75-4 s:

    11 26,2051,3519
    16 428,921,3944
    16 445,924,3947
    16 466,930,3917
    16 460,942,3919
     5 452,917,3934

So the driver pushes a snapshot from the sensor hub every ~3-4 s. Any attempt to sample
faster through sysfs is wasted - you will read the same number. Real-rate access needs an
in-process `SensorManager` client (an APK) or Termux:API driven from inside Termux with a
PendingIntent for the result. **Do not deduce sensor rate from sysfs cadence.**

## Scale factor, derived not assumed

At rest the raw magnitude measures ~4072 counts, and the ST part reports 1 g, so the driver
runs LSM6DSVTR at **+/-8 g = 4096 counts/g**. `feel` uses that constant; measured gravity
comes back 0.991 g, which is the sanity check that the constant is right.

## The `feel` command

    feel                # 10 samples, 0.5 s apart, g-vector + pitch/roll
    feel 20 0.25        # custom count/interval
    feel --raw          # raw triples only
    feel --json         # machine-readable

Files: `/root/feel.sh`, symlink `/usr/local/bin/feel`. VERIFIED 2026-11-11:
`magnitude 0.991 g (9.720 m/s^2), pitch -7.4, roll +13.9`.

## Who is reading sensors right now

18 registered listeners. Top consumers by socket count:

| pid | uid | package | listeners |
|---|---|---|---|
| 3250 | 10275 | `com.google.android.gms` | 10 |
| 8322 | 10275 | `com.google.android.gms.unstable` | 1 |
| 4726 | 10385 | `com.microsoft.launcher` | 1 |
| 2869 | 1002 | `com.android.bluetooth` | 1 |
| 4973 / 4901 / 3247 / 2785 / 2607 | system, 10285, 10159, 10052, 1001 | (resolve with `ps -A -o PID,UID,NAME`) | 1 each |

The accelerometer's own `active-count = 1` at a 10 ms period, so something is polling it at
100 Hz even though sysfs only shows 0.25 Hz.

## MCP stack and its "hyper state"

Configured under `mcp` in `/root/.config/opencode/opencode.jsonc`: `hf-mcp-server` (remote,
enabled), `suse-linux`, `google-workspace`, `openclaw` (local, enabled), `nutstore` and
`gitlab` (disabled), plus remote `agensi`.

Observed while probing:

- One generation: `opencode serve --service` -> `uv run ... suse-ops-server` -> `.venv/bin/suse-ops-server`,
  and `workspace-mcp`. The `openclaw` MCP server was **absent** from that generation.
- A second, transient generation appeared under a relay run
  (`opencode run --standalone --auto`, wrapped in `timeout 420`) which spawns its own
  `opencode serve --stdio --port 0` and therefore its **own full MCP stack**
  (suse + workspace + openclaw). It exited within minutes.
  **Each relay run costs one complete MCP stack.**
- Every one of those processes carries `TracerPid: 10007`, which is
  `/data/data/com.termux/files/usr/bin/proot --kill-on-exit`. The whole lab - both opencode
  generations, all MCP servers, the watchdog and the 18 services - sits under a single
  proot. Killing it kills everything (MEMORY-CORE F-055).
- `opencode` processes were observed in state `t` (ptrace group-stop) and back to `S`
  seconds later. That is why `pgrep -f` is not proof of liveness (DEFECT-41); use
  `loop_watchdog.sh --health`.

Loop state at probe time: `18/18 up, supervision gap: none`, heartbeat 2 s,
`--health` rc=0.
