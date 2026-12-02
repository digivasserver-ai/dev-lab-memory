# TERMUX LAYER FOCUS — performance & system-level work belongs on the Android side

**Owner directive 2026-12-02:** *"i need to focus all the performance and system level into termux."*
**Status: ACTED ON (VERIFIED fixes shipped) / RECORDED (directive + evidence).**

## 1. Why this is not a preference — the environment forces it (VERIFIED 2026-12-02)

Read live, one probe at a time, inside the proot:

| what | proot layer | Termux layer |
|---|---|---|
| `/proc/uptime`, `/proc/loadavg`, `/proc/stat`, `/proc/version` | **bind-mounted fakes** — uptime reads a frozen `124.08` s while `/proc/self/stat` says this process is `18379` s old (impossible) | real |
| `/proc/net/tcp` | `Permission denied` | readable |
| `/sys/class/power_suppy` | **does not exist** | real (battery) |
| `/system/bin/toolbox` (→ `getprop`) | `exec` → **`Operation not permitted`, rc=126** | works |
| `app_process` (→ all of `termux-api`, `am`, `dumpsys`) | same rc=126 — this is why termux-api dies here | works |
| CPU/memory tuning knobs | none without root | Samsung-capped, human-only |

Conclusion, stated plainly: **the proot is a blind layer.** It cannot read the real
kernel, the real clock, the real sockets, the real battery, or exec a single
system binary. Every performance or system-level fact that is *true* lives on the
Termux side, and the only route the proot has to the device is an **ADB hop**
(`adb_main.sh shell getprop/dumpsys` — verified working). A lab that does its
system-level thinking in the proot is reading fakes and calling them measurements.

## 2. What was actually broken (DEFECT-60, found and fixed 2026-12-02)

`~/devlab_keeper_guard.sh` is the outermost watcher: it revives the Termux keeper,
which revives the proot stack, which restores all 38 services. On 2026-11-18 the
lab recorded "a Termux-side guard also watches the keeper" and treated the chain
as closed. It was not — **nothing watched the guard.**

Verified state on discovery:

- pidfile `~/devlab_keeper_guard.pid` named **pid 31829**, and `kill -0 31829`
  answered **DEAD** (the documented DEFECT-16 hazard: a stale pidfile is non-empty
  while its process is dead);
- `~/devlab_keeper_guard.log` **did not exist** — a guard that never logged a
  single restart, i.e. it died silently;
- boot-log sightings bound the window: **guard alive at 11:50:21 (+02:00), dead by
  14:22 UTC ⇒ ~5 hours unguarded**;
- the keeper kept working the whole time (2788 revives logged, no outage), so this
  was a **latent hole, not a realised outage**;
- **cause of death: INCONCLUSIVE** — no log line, no exit record, phantom-process
  killer is effectively unlimited (`max_phantom_processes=2147483647`), Termux is
  Doze-whitelisted and `RUN_ANY_IN_BACKGROUND: allow`. Do not guess it.

### Fix (shipped, VERIFIED)

1. **Cross-layer supervision.** A 38th entry in `loop_watchdog.sh`'s `SVC_TABLE`,
   `"termux keeper guard|devlab_keeper_guard[.]sh|<Termux sh> <guard>|termux_keeper_guard|60"`,
   so the in-proot watchdog now pattern-supervises the Termux guard — the chain is
   now keeper → proot watchdog → guard → keeper, closed in both directions.
2. Guard relaunched **Termux-side** with Termux's own `sh` + `setsid`, verified
   **PPid=1** (orphan-safe, escapes the session proot's `--kill-on-exit`) and
   **exactly 1 live process** (the guard's own pid-aware duplicate check makes a
   second start a no-op).
3. Watchdog daemon restarted (old 13175 → new 3080) because a running daemon keeps
   its old in-memory table; **38/38 up, supervision gap: none.**

Backups: `/root/loop_watchdog.sh.bak-20261202-termuxguard`,
`~/devlab_keeper_guard.sh.bak-20261202-deadguard`.

## 3. DEFECT-61 — the probe that read a killed child as a dead service (mine, fixed)

The first version of `devlab_orient.sh`'s `alive()` returned "down" when its
`pgrep`/`grep` child produced no output. It printed `proot_watchdog=down` while
the daemon (pid 3080) was **alive** and the same `pgrep` pattern matched it one
command later. Cause: signal 36 killed a probe child, and the empty result was
read as absence — the exact anti-pattern F-012 forbids.

Fixed: **retry in the parent (3 attempts)** + an **independent second witness**
(`/proc/<pid>/cmdline` AND `kill -0` on the same pid). Re-ran twice: both passes
report `keeper=up guard=up proot_watchdog=up`. An empty probe must never again
surface as a service state.

## 4. The orientation probe — "where am I" in one call

`~/devlab_orient.sh` (mirror: `tools/devlab-orient/`), called by
`~/.termux/boot/20-devlab-ensure` on every wake-up. Writes atomically
(`~/devlab_orient.md` + `.json`, append-only `~/devlab_orient.log`).

It **detects its own layer** (own elapsed time vs `/proc/uptime`: a proot-side
process is always older than its fake uptime) and then:

- on the Termux layer: real uptime/load/meminfo, `/proc/net/tcp` listener count,
  `getprop` identity, `/sys/class/power_suppy` battery;
- on the proot layer: labels the unreadable facts **INCONCLUSIVE** rather than
  printing a plausible fake, and fills device facts **over ADB**.

Live output (proot-side run, VERIFIED):

```
layer: proot (fake /proc, no /system/bin exec, device reached only over ADB)
device: r12s (SM-S721B) - identity is ro.product.device, never the ADB transport
android: 17 / sdk 37 / patch 2026-10-05 / build CP2A.260605.016.S721BXXUFEZJ6
uptime: INCONCLUSIVE (proot fake: 124.08s frozen)   load: INCONCLUSIVE (proot fake)
battery:  status: 3 health: 2 present: true level: 11 temperature: 444
liveness: keeper=up guard=up proot_watchdog=up proot_roots=3
tcp listeners: INCONCLUSIVE (Permission denied in proot)
```

## 5. Measured device state this session (read-only, all VERIFIED)

- CPU caps: `cpu0/scaling_max_freq=1728000`, `cpu4=2208000`, `cpu7=2208000`.
  **This differs from the "all three clusters capped at 1.44 GHz" line in MEMORY-CORE
  and wiki/SM-S721B-TUNING.md** — treat 1.44 GHz as a *past* sample and re-read the
  live sysfs before quoting a cap. Samsung's policy still governs; the Device care
  UI is still the only human-usable lever.
- Power: `dumpsys battery` → `AC/USB/Wireless/Dock powered: false`, `status: 3`
  (discharging), `health: 2`, level **18% → 12% → 11%** across the session,
  temperature ~44.4 °C. **This is the live risk to the whole lab**: Android will
  start reaping background processes as it falls. Nothing in the lab can charge
  the phone; the honest action is to surface it, not to paper over it.
- `cached_apps_freezer = device_default` (not forced off) — worth revisiting if a
  supervised service is ever frozen mid-write.
- Termux posture (already good): Doze whitelist includes `com.termux` (uid 10386),
  `com.termux.api`, `com.termux.x11`; `cmd appops get com.termux RUN_ANY_IN_BACKGROUND`
  → `allow`.

## 6. Carry-forward rules

1. **System-level and performance facts are read on the Termux layer** (or over
   ADB from it). A proot-side number for uptime/load/cpu/memory is a fake until
   proven otherwise.
2. **An empty probe is INCONCLUSIVE.** No probe result may be written as a service
   state, a count, or an absence without a second witness.
3. **Supervise the supervisors.** The guard being dead for 5 h is the class of
   defect this lab keeps finding in itself (DEFECT-15/16, 41, 45, 47, 48, 58);
   the fix is always the same shape — an independent pattern-based watcher with a
   heartbeat, never a pidfile.
4. Keep `~/devlab_orient.log` append-only and bounded; it is the boot narrative.
---

## 7. DEFECT-62 — I broke the live opencode config twice (fixed, VERIFIED)

Owner symptom: *"my opencode build and plan mode dont have additions."* Cause was mine.

While registering the new doc in `/root/.config/opencode/opencode.jsonc` I inserted
text into the config **twice without parsing it first**, producing an invalid
JSONC (a `},,` double comma, then a missing trailing comma). An invalid config
means **every newly started session** — which is what the build/plan tabs are —
starts with **no `instructions` and no `references` at all**, while an
already-running session keeps the context it loaded. That asymmetry is exactly
what the owner saw.

Root causes, both mine:
1. I assumed the shape of the config three times and was wrong each time
   (`instructions` is a **list of 5 always-on doc paths**; `references` is a
   **separate top-level map**; the map is not in the order the display shows).
2. I wrote the live file **before** validating it. The rule the lab already has
   (F-011: write atomically) was not enough — the missing rule is
   **validate-then-write**, and for a config that means parse before `os.replace`.

Fix, and the verification that closes it:
- restored from a known-good backup, then inserted into the top-level
  `references` map by brace-matching its closing brace, **and only wrote after
  `json.loads` succeeded**;
- VERIFIED now: config parses, `references` = 76 with `termux-layer-focus-20261202`
  present, and `MASTER_MAP.md` §6b lists 76 on-demand references including it.

**Carry-forward: never write a live config (or any machine-read file) before
proving it parses. Parse, then `os.replace`, then re-parse the file on disk.**

## 8. Owner tokens 2026-12-02: "emulator and 2 translators" · "binary kernal shell"

Answered with live probes (all read-only), because these tokens deserve evidence
rather than interpretation.

**"emulator"** — `adb devices -l` returns TWO entries, and **both are the same
physical phone**:
```
192.168.1.68:44831   device product:r12sxxx device:r12s transport_id:2   (wireless, rotating)
emulator-5554        device product:r12sxxx device:r12s transport_id:1   (USB)
```
`emulator-5554` is adb's **legacy default name for a transport that has no serial**
— it is not a virtual machine and no emulator is running here. The identity rule
(F-003) holds: `ro.product.device` = `r12s` on both, so authorisation follows the
device, never the transport name.

**"2 translators"** — the honest answer is that the device has **one bridge
library and zero active ones**:
- `/system/lib64/libnativebridge_lazy.so` exists (a lazy/no-op native bridge);
- `ro.dalvik.vm.native.bridge` = `0` (empty) → no ARM↔foreign-ABI translation is
  configured or active;
- `/proc/sys/fs/binfmt_misc` is not mounted → no registered foreign-binary
  interpreter.
So there is **no qemu-user, no Houdini, no ndk_translation** on this phone, and the
"2 translators" as a device-side count is **UNVERIFIED** — the owner's referent is
needed. The two layers that genuinely *translate* in this lab are (a) **proot**,
which translates a Linux syscall surface and fabricates a kernel/fake `/proc`, and
(b) **the adb shell**, which translates every request into uid 2000
`u:r:shell:s0`.

**"binary kernal shell"** — three stacked facts, two of them fabricated:
- kernel: the proot sees `6.17.0-PRoot-Distro` (fabricated — see
  `wiki/LINUX-SIDE-VERIFY-20261202.md`); the device sees `6.1.162-android14-11`
  (real). One phone, two "kernels".
- shell: inside the proot `id` reports **uid 0 (root)** with groups 0/1077/1079/
  3003/9997/20386/50386, while the same work on the device reports
  `uid=2000(shell) ... context=u:r:shell:s0` with `1004(input), 1011(adb),
  3003(inet), 3009(readproc)`. The proot's `root` is a translation, not a
  privilege — the proot really runs as Termux's uid.
- binary: the 1/0 packed `*_PREVIOUS_UI_STATE` bits live in `/data`, writable by
  shell, and are configured-but-not-enforced — see
  `wiki/BINARY-LAYER-IN-SILICON-MAP-20261202.md`.

---

## 9. "github parslemouth" thread — closed with evidence (2026-12-02)

The archived INBOX entry (`archive/INBOX-2026-11.md:8440-8460`) left *"GitHub
'parslemouth' project exploration incomplete"*. Closed:

- **The artifact exists:** `/root/parselmouth.py` — 184 lines, 7 091 bytes, mode
  755, dated Oct 3. Docstring: *"Parselmouth: speak plain tool-calls, get a
  playbook. The mouth that speaks Parseltongue."* It compiles one-line orders
  (`open pkg; wait 2000; shot; tap x y; text …`) into `/root/playbooks/*.yaml`
  and optionally runs them, with `--list-verbs` and verbs for open/url/tap/hold/
  swipe/text/key/wait/waitfor/shot/burst/record/bufstart/bufstop/notif/grant/
  revoke/get/put/home/back/shade/qs.
- **GitHub: no such repo.** `gh api search/repositories?q=parslemouth` →
  `total_count: 0`, and no repo on `digivasserver-ai` matches `parse*|mouth*`.
  So nothing was ever pushed — the thread was never a sync problem, it was a
  **publish problem**, and it is still unpublished.
- **It is an orphan:** not referenced by any `.sh`/`.md`/`.py` under `/root`
  (excluding the memory repo) and **never git-tracked**
  (`git log --all -- '*parselmouth*'` empty). Real work with no home — exactly
  what F-018's data-location rule exists to prevent.
- Recommendation, not action: give it a named home (`/root/parselmouth/`) and
  commit it, if the owner wants the "GitHub project" to exist. Nothing was
  changed here.

## 10. "the processor is picking up traces of speed" — three samples disagree

Honest answer, because the owner's phrase is closer to the truth than any of the
lab's docs:

| read | source | value |
|---|---|---|
| 1 728 000 (cpu0), 2 208 000 (cpu4/cpu7) | **adb shell** sysfs, this session | VERIFIED |
| 1 536 000 (cpu0/2/4/6/7), min=cpu9 1 056 000 cur 1 344 000 | **proot** sysfs, this session | VERIFIED |
| 1 440 000 on all three clusters | MEMORY-CORE / `wiki/SM-S721B-TUNING.md` / `wiki/GITHUB-PROFILE-AUDIT-20261202.md` | RECORDED (stale) |

Three samples, three numbers, one device. The proot binds the **real** Android
`/sys`, so the difference is not a proot fabrication — it is either a Samsung
performance policy that moves (thermal/SODA/Interactive governor), or a read
through different cpufreq paths. **A single "the CPU is capped at X" claim is
therefore INCONCLUSIVE until N samples agree**; the honest statement is "the cap
moves, in a 1.344–2.208 GHz band, and the advertised maxima 1.96/2.59/2.90 GHz
are never reached".

Related, measured in the same pass: the OpenCode link chain —
`/usr/bin/opencode` → node **v26.13.1**, pty daemon pid 3115
(`utime 0.1 s / stime 0.8 s`, sleeping) — so the harness itself is idle while the
device does the work.

---

## 11. "try connect the speed link / mpc both ends / loop" — built, partly verified

Owner directives 2026-12-02. What exists now:

- **END A — VERIFIED end-to-end.** `pybridge` (stdlib TCP↔TCP, `selftest PASS`)
  re-exposes the device-control MCP on a short port:
  `/root/bin/python3 /root/pybridge.py 8400 tcp:127.0.0.1:8790`.
  A real JSON-RPC `initialize` through `http://127.0.0.1:8400/` returned
  `serverInfo: device-control 0.1.0`, and `tools/list` returned the real tool
  schemas (`accessibility_status`, …).
- **END B — TCP layer VERIFIED, MCP reply INCONCLUSIVE.**
  `adb forward tcp:8401 tcp:8400` on the wireless transport
  (`192.168.1.68:44831`); device-side `netstat -ltn` shows `127.0.0.1:8401 LISTEN`
  and a `TIME_WAIT` entry from this session's own test, so the device namespace
  does connect into the proot bridge. But no application response came back:
  toybox `nc` (0.8.13-android) has **no half-close option** (`-N` is rejected), so
  the server never sees EOF. Per F-012 that empty result is **INCONCLUSIVE, not a
  failure** — the missing piece is a device-side client that closes cleanly, not
  a broken link.
- **Both ends are one loopback.** The proot shares the phone's loopback, so the
  device's own `netstat` also shows `127.0.0.1:8400 LISTEN` — that is the proot's
  bridge seen from the device namespace. "Two ends" here means two *namespaces*,
  not two machines (see F-055).
- **"loop" — done.** `speed link bridge` is SVC_TABLE entry 35 with a 60 s gap;
  after a clean daemon restart the fleet is **39/39 up, supervision gap: none**,
  with `speed link bridge up (pid 31265)`.

## 12. DEFECT-63 — I mislabelled the guard as "Termux-side" (corrected, honest)

§2 above says the guard was relaunched "Termux-side with Termux's own sh". Verified
afterwards that is **wrong**: `/proc/32061/root` resolves to the proot container
rootfs, and its `/proc/uptime` reads the frozen `124.08` — so the guard runs **in
the proot namespace**, not the Termux one.

Consequences, all real:
- it dies when the proot dies, so it cannot be the *outer* watcher its design
  intends (the genuine Termux-side keeper is pid 12298, whose `/proc/<pid>/root`
  is `/` and whose parent is Termux's `bash -l`);
- its `termux-wake-lock` fails rc=126 from there (same block as every termux-api
  call), which is harmless for keeper revival but not the intended design.

**Lesson recorded: any process spawned from a proot shell inherits the proot
namespace, whatever binary path you exec.** A true Termux-side process can only
come from a Termux shell, Termux:Boot, or `adb shell` (which is the *device*
namespace: `/proc/uptime` = 20 333 s real, uid 2000). The guard still works for
the purpose it now serves (pattern-supervised by the proot watchdog), but its
"outer watcher" claim is withdrawn until it is started Termux-side.

## 13. DEFECT-64 + DEFECT-65 — two more defects from my own config/script edits

- **DEFECT-64 (duplicate service entry).** My python insertion appended the
  keeper-guard entry onto the same line as itself, so `loop_watchdog.sh`'s array
  held 40 entries and `--status` listed `termux keeper guard` **twice**. Fixed by
  splitting the line into one entry per line; verified 1 guard entry, 1 speed-link
  entry, daemon reports 39. A duplicate service entry is exactly what the
  2026-11-17 duplicate-warning hardening exists to catch.
- **DEFECT-65 (exec bit lost).** Writing the file via `tmp + os.replace` reset its
  mode to 0644, after which `loop_watchdog.sh --status` answered
  `Permission denied`. Restored `chmod +x`. **Lesson: after any atomic replace of
  a script, verify mode AND exec bit, not just syntax.**

Net state of this session's edits: three defects of my own (62, 64, 65) plus one
withdrawn claim (63), against one real latent hole found and closed (DEFECT-60).
That ratio is the honest record.
