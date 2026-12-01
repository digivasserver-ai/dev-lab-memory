# PROCESS VISIBILITY IN THIS PROOT — app processes vs system processes, and the three roots

**Probed 2026-12-01 19:0xZ, read-only.** Question: *what are the Android running processes and the
system running processes?*

The answer has a structural half and a numeric half. The structural half is the important one: **from
inside this proot you can see exactly one Android uid — your own — and zero system processes.** Not
because they are not running, but because two layers hide them.

---

## 1. What `/proc` actually gives us

`/proc` is mounted `rw,relatime,gid=3009,hidepid=invisible`.

| measurement | result |
|---|---|
| numeric pid entries visible | **115** |
| distinct uids among them | **1** — `u0_a10386` (Termux) |
| processes owned by uid 0 / 1000 / 2000 / 9999 | **0** |
| total threads | **425** |
| total RSS | **694 MB** |

Every single visible process belongs to the Termux app uid. There is no `system_server`, no `zygote`,
no `init`, no `shell`, no `nobody` — **and their absence is a permission effect, not a shutdown.**
`hidepid=invisible` plus the per-app mount namespace mean an app uid sees only its own processes.

> **The rule: a proot-side process scan that returns "only our stuff" is INCONCLUSIVE about the
> device.** It cannot distinguish "nothing else is running" from "nothing else is visible". Reporting
> it as the device's process list is the misread this document exists to prevent.

## 2. The device-wide counters are frozen fakes — do not quote them

This is the trap that nearly produced a false finding. `/proc` here serves **static files** for the
aggregate counters:

| file | looked like | actually |
|---|---|---|
| `/proc/uptime` | `124.08 1164.47` → "device rebooted 2 min ago" | **frozen** — `delta 0.00 000` across a 3 s sleep |
| `/proc/loadavg` | `0.12 0.07 0.02 2/165 765` → "165 processes on the device" | **frozen** — byte-identical after 2 s |
| `/proc/stat` | `processes 772`, `btime 1680020856` (March 2023) | **frozen** — byte-identical after 2 s |

And `/proc/uptime` is not merely stale, it is **impossible**: our own process reports a `starttime` of
**21 872.6 s** after boot, which is 21 748 s *later* than the 124 s the same kernel claims. So:

- the "the phone just rebooted" reading is **REFUTED**;
- the kernel's real uptime is **≥ 21 872 s ≈ 6.1 h**, derived from `starttime` (a per-process value that
  *is* live), not from the frozen file;
- `2/165` and `processes 772` are **not device numbers** and must never be cited.

This matches the standing note that proot's `/proc/vmstat` is fake and that `/proc/uptime` must be read
over adb — now confirmed for `loadavg` and `/proc/stat` too.

## 2a. WHY they are frozen, and how to get the real values anyway (VERIFIED 2026-12-01)

The mechanism was never "proot fakes /proc". `/proc` is a genuine procfs mount
(`0:21`, `master:2`, `rw,gid=3009,hidepid=invisible`). proot-distro **bind-mounts static
snapshot files from the container's own `sysdata/` directory over individual entries**:

```
/proc/uptime  -> .../proot-distro/containers/tumbleweed/sysdata/uptime
/proc/loadavg -> .../sysdata/loadavg
/proc/stat    -> .../sysdata/stat
/proc/vmstat  -> .../sysdata/vmstat
/proc/version -> .../sysdata/version
(+ /proc/sys/kernel/{overflowgid,overflowuid,cap_last_cap}, /proc/sys/fs/inotify/max_user_watches)
```

Read the list yourself — it is authoritative, not inferred:

```
grep ' - bind ' /proc/self/mountinfo | grep '/proc/'
```

Those snapshots were written at **container install** time, which is why `/proc/uptime` says `124.08`
and `/proc/version` says `Linux version 6.17.0-PRoot-Distro`. `/proc/meminfo` is **not** shadowed and
stays live.

**A bind mount can shadow a file, but it cannot shadow a syscall.** So the real values are one call
away, with no adb and no privilege:

| reading | shadowed file (ignore) | real value |
|---|---|---|
| uptime | `124.08` | `time.clock_gettime(CLOCK_BOOTTIME)` → **22 231 s (6.18 h)** |
| loadavg | `0.12 0.07 0.02` | `os.getloadavg()` (sysinfo(2)) → **19.53 20.08 20.33** |
| cores | — | `os.cpu_count()` → **10** |
| RAM | — | `sysconf(SC_PHYS_PAGES)`×`SC_PAGE_SIZE` → **7.06 GiB** |

Note the size of the lie: the shadowed loadavg says the phone is **idle**, while the real device is at
**load ≈ 20 on 10 cores (ratio 1.95 = saturated)**. Any load/health claim taken from `/proc/loadavg`
here is not merely stale, it is inverted.

Tool: **`/root/bin/proc_report [--adb] [--json] [--top N] [--gap SEC]`** — one process, one listdir +
one `status` + one `cmdline` read per pid (no spawn-per-pid, per F-010), prints the shadow map, the real
syscall truth, the visible process table, and proot roots with `TracerPid`.

What this does **not** recover (stated, never faked): the device-wide process list (`hidepid=invisible`)
and the Android build props (`getprop` EPERM, `/system/build.prop` mode `0600 root`,
`/dev/__properties__` denied). Those need uid 2000 (adb shell / Shizuku `rish`) or root.

## 3. Application processes (what we *can* see)

The whole lab in 115 processes / 425 threads / 694 MB:

| pid | process | RSS | threads |
|---|---|---|---|
| 18830 | `opencode` (this session) | 151 MB | 21 |
| 11742 | `opencode serve` | 144 MB | 27 |
| 28794 | `openclaw-gateway` | 77 MB | 23 |
| 15981 / 10163 | `.cline` hub daemons | 51 / 41 MB | 16 / 17 |
| 21580 | `opencode serve` | 26 MB | 17 |
| 29490 | `sentinel_t10` emitter | 16 MB | 1 |
| 28249 | `whatsapp serve` | 7 MB | 14 |
| 5185 | `java` (Termux JDK 17) | 6 MB | 43 |

Three `opencode` servers and two `.cline` daemons are running simultaneously — that is the largest
single memory cost in the lab, not the 40-odd python services.

## 4. CORRECTION to F-055: there are THREE proot roots, not one

`MEMORY-CORE` F-055 states "one proot holds the whole lab … so that proot exiting SIGKILLs everything
at once." **That is no longer true.** Three top-level `proot` processes exist, each `TracerPid=0`, and
they behave differently:

| proot | flags | processes | what it holds |
|---|---|---|---|
| **9957** | `--link2symlink --sysvipc` — **no `--kill-on-exit`** | **75** | the lab: `loop_watchdog.sh`, kazang/social/meta-business MCPs (8791-8793), openclaw gateway, `ollama serve`, social listener, 66 more |
| **11096** | `--kill-on-exit` | **10** | `adb` **server** (pid 12031), `.cline` daemons, `terminal_server.py:8081`, Termux JDK 17, `digivas-pocket` dashboard |
| **23055** | `--kill-on-exit` | **2** | `opencode` (18830) **and this session's bash** (23084) |

Two consequences that change operating behaviour:

1. **This session lives in a 2-process proot (23055) that is separate from the lab (9957).** Restarting
   or killing the session proot does **not** restart the 75 supervised services, and vice versa.
2. **9957 has no `--kill-on-exit`.** If it exits, its 75 children are *orphaned and keep running*,
   reparented to init — a zombie fleet with a dead supervisor rather than a clean shutdown. `loop_watchdog`
   would then be dead while the services it supervises stay alive, which is exactly the DEAD-but-matching
   failure mode `--health` was built to catch.

## 5. System processes — and the one probe that would show them

| route to uid 2000 | state |
|---|---|
| `adb shell ps -A` | **transport down** (`adb devices -l` empty) |
| `rish` (Shizuku) | routes through `adb` → same outage |
| `device-control` MCP | ADB-backed → same |
| proot `/proc` | **structurally blind** (§1) |

Note the precision: the **adb server is running** — pid 12031, `adb -L tcp:5037 fork-server server` —
so `adb devices -l` returning empty is a **missing device transport**, not a dead server. Nothing on the
proot side starts or stops the transport.

Settled by one human action on the phone: **Developer options → Wireless debugging ON**, or USB + RSA
confirm. Then `adb shell ps -A -o PID,PPID,USER,NAME | awk '{print $3}' | sort | uniq -c | sort -rn`
answers the original question in a single call.

## 6. Related
- `wiki/SIGNAL-36.md` — the `traced_perf` killer; its `/proc/<pid>/comm` is unreadable from here for the
  same reason: it is a `nobody`-owned process.
- `wiki/ADB-ROUTE-STORAGE-PARTITIONS.md` — what ADB routes through (a socket, never storage).
- `MEMORY-CORE.md` F-055 — **corrected by §4 above.**
