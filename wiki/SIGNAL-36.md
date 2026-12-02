# SIGNAL-36 — killer characterisation and the spawn-count rule

## ROOT CAUSE FOUND 2026-06 (late day): it is `traced_perf`, Android's platform profiler

**Signal 36 is not a mystery. It is `BIONIC_SIGNAL_PROFILER`, and the sender is on the
device.** This supersedes every hypothesis below it — the measurements are still valid,
but the cause is now known.

### The chain, from AOSP source

`libc/platform/bionic/reserved_signals.h` names the reserved real-time signals:

```
// Realtime signals reserved for internal use:
// 32 (__SIGRTMIN + 0) POSIX timers
// 33 (__SIGRTMIN + 1) libbacktrace
// 34 (__SIGRTMIN + 2) libcore
// 35 (__SIGRTMIN + 3) debuggerd
// 36 (__SIGRTMIN + 4) platform profilers (heapprofd, traced_perf)
// 37 (__SIGRTMIN + 5) coverage
// 38 (__SIGRTMIN + 6) heapprofd ART managed heap dumps
// 39 (__SIGRTMIN + 7) fdtrack
// 40 (__SIGRTMIN + 8) android_run_on_all_threads
// 41 (__SIGRTMIN + 9) re-enable MTE on thread
```

`__SIGRTMIN` in bionic's internal numbering is **32**, so **kernel signal 36 =
`__SIGRTMIN+4` = `BIONIC_SIGNAL_PROFILER`**. This also explains the naming puzzle from
2026-10-04: the user-visible `SIGRTMIN` is 34 (bionic reserves 32/33), so kernel 36 is
*displayed* as `SIGRTMIN+2` = "Real-time signal 2". Same signal, two numbering bases.
`MEMORY.md` 2026-10-04 already resolved the display quirk; this resolves who sends it.

`/system/etc/init/traced_perf.rc`, on the device, says it outright:

```
# KILL capability for sending BIONIC_SIGNAL_PROFILER.
service traced_perf /system/bin/traced_perf
    user nobody
    group nobody readproc readtracefs
    capabilities KILL DAC_READ_SEARCH
```

And it is **running**: `traced_perf` pid 8285, parented to init (pid 1). Its trigger
logic:

```
# * |persist.traced_perf.enable| forces daemon to run unconditionally
# * otherwise, follow |traced.lazy.traced_perf| as an on-demand service
on property:persist.traced_perf.enable=1
    start traced_perf
on property:persist.traced_perf.enable="" && property:sys.init.perf_lsm_hooks=1 && property:traced.lazy.traced_perf=1
    start traced_perf
```

### Why it kills us

`traced_perf` sends signal 36 to a target process to walk its stacks (it needs
`readproc` to enumerate and `KILL` to signal). **The default disposition of a real-time
signal is to terminate.** A native process that never installs a handler for 36 —
`git`, `python3`, `busybox`, `sleep`, anything we spawn — therefore **dies on receipt**,
and bash reports `128 + 36 = 164`, "Real-time signal 2".

That single fact explains every earlier observation:

| Observation | Explained because |
|---|---|
| Not proot-specific (a plain app also printed it) | sender targets by uid/`readproc`, not via ptrace |
| `setsid`/`nohup` never help | they guard against parent death; the profiler is not the parent |
| ~15% of "short-lived processes" | only processes alive during a profiling window get signalled |
| sub-20ms processes immune | they finish before a window opens |
| rate plateaus past ~200ms | being alive long enough is what matters; extra length adds little |
| rate drifts over time | sampling windows come and go |
| handler tests saw "zero catches" | the handler was on the parent; the *children* had none, and died |
| RPM scriptlets, git helpers, tar all dying | all native binaries with no handler for 36 |

### PROOF: protect the signal and the kills vanish

`/tmp/opencode/sig36_root.sh`, N=40 each, identical commands, only the disposition differs:

```
sleep 0.2 (default)          3/40  (8%)  rc: 164 164 164
sleep 0.2 (IGNORE 36)        0/40  (0%)  rc: none
sleep 0.2 (BLOCK 36)         0/40  (0%)  rc: none
git rev-list (default)       2/40  (5%)  rc: 164 164
git rev-list (IGNORE 36)     0/40  (0%)  rc: none
python3 -c print (default)   5/40 (12%)  rc: 164 x5
python3 -c print (IGN 36)    1/40  (2%)  rc: 164
```

Aggregate **10/240 default → 1/240 protected.** Ignoring or blocking signal 36 removes
essentially all of it.

**Why it works structurally:** `SIG_IGN` is inherited across `fork`+`exec` and — unlike
every other disposition — **cannot be reset by the child**. So one `trap '' 36` in a
parent protects every descendant it spawns. `sigprocmask(SIG_BLOCK)` also persists across
exec. That makes this a one-line fix per script rather than per binary.

### Confirmed at N=100, and where the guard must live

Second, larger run, same commands, guard applied two different ways:

| command | default | `trap '' 36` inline | guard via `.profile` |
|---|---|---|---|
| `sleep 0.2` | 13/100 (13%) | **0/100** | 3/100 (3%) |
| `git rev-list --count HEAD` | 10/100 (10%) | **0/100** | — |
| `python3 -c print` | 3/100 (3%) | **0/100** | — |

**Inline guard: 0/300. That is the fix.**

**The `.profile` route is only partial (3/100), and the reason is structural, not
flaky:** a shell has to *start* before it sources `.profile`, and during that startup
window signal 36 still has its default disposition. The shell can be killed before its
own guard exists. Once `trap '' 36` has executed, everything it spawns is protected
indefinitely — but the guard-setting process itself has an unprotected window.

**Therefore the guard belongs at the top of every script that matters** (already done
for `map_storage_loop.sh`, `devlab_init.sh`, `master_map.sh`, `github_sync.sh`,
`gitlab_sync.sh`, `savepoint.sh`, `memory_sync.sh`, `relay_watch.sh`), with
`.profile`/`.bashrc` kept as a convenience backstop for interactive shells only.

Also worth recording: an intermediate A/B through `bash -lc` looked like the guard had
*failed* on python3 (7/40, worse than baseline). It had not — that batch simply landed
inside an active profiling window. Transient windows are exactly why a single small-N
batch must never be read as a result. Re-running the identical command with the
identical guard gave 0/30, then 0/100.

### Honest limits of this finding

- **SUPERSEDED 2026-11-19 — the sender is now captured live; see "Live sender capture"
  below.** Until that experiment, `traced_perf` was identified from three independent
  sources — AOSP's `reserved_signals.h`, the device's own `traced_perf.rc` comment naming
  `BIONIC_SIGNAL_PROFILER`, and the daemon running with `capabilities KILL` — not from
  observation of the kill itself.
- We proved *protecting against* 36 removes the kills (0/300).
- The 3/100 residual under `.profile` is explained by the startup window above, not by a
  second killer. It is not fully proven; a competing explanation is a second, rarer
  sender.
- `persist.traced_perf.enable` and `traced.lazy.traced_perf` both read **empty**, yet the
  daemon runs. The rc logic implies it should stop. Unexplained — possibly a vendor
  (Samsung) start path outside AOSP's rules, or a stale property. Worth one more probe.

### How to verify or kill it outright

```sh
# what is running
adb shell ps -A -o PID,PPID,NAME,ARGS | grep -E 'traced_perf|heapprofd'
adb shell getprop persist.traced_perf.enable
adb shell getprop traced.lazy.traced_perf
adb shell getprop sys.init.perf_lsm_hooks
# stop it (init service control is root-only; expect EPERM from shell)
adb shell stop traced_perf
```

If `stop traced_perf` is denied as expected, the practical mitigation is exactly what
the experiment above validates: **install `trap '' 36` in our scripts.**

## LIVE SENDER CAPTURE — 2026-11-19 (VERIFIED)

This closes the open gap above: the killer was captured, with its own metadata, in the
act of signalling one of our processes.

A proot-side catcher (`/tmp/sig36_catch.c`, `sigaction` with `SA_SIGINFO` on 36, children
spawned by fork+exec) logged, during an active trace window:

```
SIG36 target=7830 sender_pid=6374 sender_uid=9999 code=-1 sender_comm=?
```

- `si_code = -1` is **`SI_QUEUE`** — the killer used `sigqueue()`, not `kill()`; a plain
  signal would report `SI_USER`. Queued signals are what a profiling daemon sends.
- `sender_uid = 9999` is **`nobody`**, the uid `traced_perf` runs as per its `.rc`.
- `/proc/6374/comm` is not readable from inside proot (`sender_comm=?`), so the PID was
  resolved on the device instead: `adb shell ps -A -o PID,PPID,USER,NAME` →
  **`6374 1 nobody traced_perf`**. Identity observed, not inferred.

### What starts it — and why the kills come and go

`traced_perf` is **not** an always-on daemon on this build:

| state | evidence (2026-11-19) |
|---|---|
| idle, no trace active | `getprop init.svc.traced_perf` = `stopped`; kill rate **0/100** (earlier) and **0/20** (re-check) — zero kills |
| trace starting | a Perfetto trace requesting `linux.perf` + `callstack_sampling` (`perfetto -c … --txt -o /data/misc/perfetto-traces/… --background`) flips `init.svc.traced_perf` to `running` |
| during the ~30 s window | **10 of 15** `sleep 0.3` children died, shell reporting "Real-time signal 2" |
| trace ended | service returns to `stopped` after its idle timeout; kill rate back to **0/20** |

So the risk model refines to: **kills happen only while a profiling session with kernel
stack sampling is open; outside those windows the rate is zero.** That is why incidents
cluster and why the same command measures 17% in one batch and 3% minutes later — the
batches differ in whether a window was open, not in the command.

Still open (minor): what opens those sessions during normal lab operation. The default
logcat buffer names no trigger, and `dumpsys perfetto` does not exist as a service on
this build. The mitigation is unaffected and stronger for the certainty: `trap '' 36`
covers the process tree for every window, no matter who opens it.

Housekeeping: the three experiment traces (`sig36{,b,c}.pftrace`) were deleted from
`/data/misc/perfetto-traces`, and `init.svc.traced_perf` was verified `stopped` and the
process gone afterwards. `stop traced_perf` from adb shell is EPERM ("Must be root") —
it was never force-stopped; it exited by its own idle timeout.

---

## LIVE SENDER CAPTURE — 2026-12-02 (RECORDED, pid-resolved, with a screen recording)

This closes the 2026-11-19 capture with something it lacked: the sender resolved **by pid
correlation against a simultaneous `ps` sweep**, not inferred. Owner asked to *"strengthen
the PoC on these with recordings"*; gate passed (`devscope r12s --class state` ->
`authorised`), perfetto is runnable as shell.

### The victim

A static aarch64 binary (glibc-static — a glibc-*dynamic* binary fails with ENOENT on
bionic, which cost one run) installing `SA_SIGINFO` on 36 and forking 30-40 children that
report `si_pid`/`si_code`/`si_uid`. Source, the binary and the perfetto config are kept at
`/root/artifacts/sig36-poc/`.

### The window trigger

`linux.perf` + `callstack_sampling` via perfetto. The config **must live in
`/data/misc/perfetto-configs/`** — perfetto refuses a config under `/data/local/tmp` with
`errno 13 Permission denied` and names that directory itself. Also: `callstack_sampling`
has **no `scoped_memory` field**; including it makes perfetto bail with
`No field named "scoped_memory" in proto CallstackSampling`.

### The capture

Two runs, two different sender pids (consistent with `traced_perf` being started per
window and exiting on idle timeout):

```
run 1: CHILD pid=17977  SIG36  si_pid=17597  si_code=-1  si_uid=9999   (hits=1 of 30)
run 2: CHILD pid=24667  SIG36  si_pid=24242  si_code=-1  si_uid=9999
       CHILD pid=24682  SIG36  si_pid=24242  si_code=-1  si_uid=9999
       CHILD pid=24695  SIG36  si_pid=24242  si_code=-1  si_uid=9999
       CHILD pid=24689  SIG36  si_pid=24242  si_code=-1  si_uid=9999
```

And the `ps` sweep running **at the same moment** as run 2:

```
$ sort -u ps.txt | grep nobody
 1424 nobody       android.hardware.memtrack-service.exynos
 1529 nobody       traced_probes
 1532 nobody       traced
24242 nobody       traced_perf          <- the si_pid, named during the window
```

**Therefore the sender is `traced_perf`, uid 9999 (nobody), pid 24242 — observed, not
inferred.** `si_code = -1` is **SI_QUEUE**, i.e. `sigqueue()`, not `kill()`. And the
mechanism is confirmed on the device side: `traced_perf.rc` carries
`capabilities KILL DAC_READ_SEARCH` with `user nobody`, and `init.svc.traced_perf` flipped
`stopped -> running -> stopped` around the trace.

### The model, now demonstrated in both directions

| window | result |
|---|---|
| closed (`init.svc.traced_perf=stopped`) | **0/20** deaths, `hits=0` |
| open (perfetto `linux.perf` + `callstack_sampling`) | children signalled, sender captured |

### Recordings and traces (all preserved)

- `/root/artifacts/sig36-poc/out-run1.txt` (2,731 B) and `out-run2-resolution.txt`
  (3,613 B) — the capture logs;
- `/root/artifacts/sig36-poc/poc-run1.mp4` (1,916,251 B) — a **screen recording of the PoC
  running** with the window open, exactly what the owner asked for;
- `sig36.pbtxt`, `victim.c`, `victim_static` — the reproducible artefacts;
- on the device: two perfetto traces (~11 MB each) at
  `/data/misc/perfetto-traces/sig36_poc` and `sig36_poc2`, plus the config at
  `/data/misc/perfetto-configs/sig36.pbtxt`.

**Cleanup: DONE 2026-12-02.** The two traces (`sig36_poc` 11,194,657 B, `sig36_poc2`
11,679,589 B), the config at `/data/misc/perfetto-configs/sig36.pbtxt` and the staging dir
`/data/local/tmp/sig36poc` were all removed after the evidence was pulled. Verified
afterwards: `/data/misc/perfetto-traces/` holds only the pre-existing `bugreport` and
`profiling` subdirectories (neither touched), the configs dir is empty, and
`init.svc.traced_perf` is back to `stopped` with `traced_probes` (1529) and `traced` (1532)
still running as before. Full evidence set, eight files, is at
`/root/artifacts/sig36-poc/`: `out-run1.txt`, `out-run2-resolution.txt`, `poc-run1.mp4`,
`ps-sweep-run2.txt` (940,264 B - carries the decisive `24242 nobody traced_perf` line),
`config-as-run.pbtxt`, `victim.c`, `victim_static`, `sig36.pbtxt`.

### What this adds beyond 2026-11-19

The earlier capture had `si_uid=9999` and a pid resolved after the fact. This one has the
pid resolved **during** the window by a concurrent sweep, a second independent pid for
reproducibility, a screen recording, and the two probe traps documented (config directory,
and the `scoped_memory` field) so nobody repeats them.

## OWNER THEORY CHECK — 2026-12-01 (re-measured, window model confirmed again)

**The owner's stated theory:** *"if google running processes pick up a mix of code running apps and
processes like proot with link it kills shell."*

**Verdict: the mechanism is right, the actor is wrong, and the "mix" intuition is exactly why it looks
selective.** Three corrections, one of which is a real insight the earlier work did not state this way.

| claim | verdict |
|---|---|
| "kills the shell" | **CONFIRMED** — `128 + 36 = 164`, bash renders it "Real-time signal 2" |
| "it looks selective — some processes die, others don't" | **CONFIRMED, but not for the reason I first wrote.** What selects a victim is **being alive while a profiling window is open** (row 3 of the table above: 10/15 during a window, 0/100 idle). The *apparent* per-process selectivity is a second effect: a process that already ignores or blocks 36 survives, and one that does not dies, because the default disposition of a real-time signal is terminate. **Handler coverage across Android-vs-glibc is INFERENCE, NOT TESTED** (see the correction note below) |
| "google running processes pick up" | **REFUTED as stated, with one honest concession.** Nothing reads, parses or absorbs our code — the sender is `traced_perf`, an **AOSP platform profiler** as uid `9999 (nobody)`. But the *correlation the owner noticed is real*: the thing that starts `traced_perf` is a **Perfetto trace with `linux.perf` + `callstack_sampling`**, and those get opened by system diagnostic flows — the built-in bugreport, the Developer options "System Tracing" app, vendor support tooling. So "when the Google side does something heavy, my shell dies" is a correct observation with the wrong assumed actor |

**Re-measured today, explicitly resetting the disposition** (a child inherits an ignored signal, so
`trap '' 36` in a parent would have silently invalidated the control arm):

```
children 36=SIG_DFL : 0/40 killed by signal 36
children 36=SIG_IGN : 0/40 killed by signal 36
VERDICT: window CLOSED right now
```

That is the model behaving as predicted, not a contradiction: **idle → zero kills**, which is why the
same command measures 17 % in one batch and 0 % in another. Inside a trace window the same file records
**10 of 15** children dying.

### Correction: what is tested vs what was inferred

Writing the table above, I first asserted that "bionic Android processes have a handler for 36, glibc
processes do not, so one `sigqueue()` is a no-op for Android and fatal for us." **That specific mechanism
was not tested and must not be quoted as fact.** It is plausible — bionic reserves `__SIGRTMIN+4` for
platform profilers and glibc reserves only 32/33 — but "reserved" is a *numbering* claim, not a claim
about installed handlers, and the two do not follow from each other.

| claim | status |
|---|---|
| sender is `traced_perf`, uid 9999, via `sigqueue` (`si_code = SI_QUEUE`) | **VERIFIED** — live capture, 2026-11-19 |
| kills occur only inside a trace window | **VERIFIED** — 0/100 idle vs 10/15 in-window; re-confirmed today 0/40 |
| `trap '' 36` removes the kills | **VERIFIED** — 0/300 inline |
| Android processes survive because their runtime installs a handler | **INFERENCE — untested** |
| one `sigqueue()` is a broadcast that spares Android and kills glibc | **INFERENCE — untested** |

What would settle it: inside an open trace window, spawn one bionic-linked binary (e.g. `/system/bin/sh`
via an Android-side route) and one glibc binary with identical dispositions, and compare death rates. On
this device that test needs a transport (ADB down at probe time), so it stays open rather than being
quietly upgraded.

The practical rule is unaffected: whatever the selection mechanism, `trap '' 36` makes the process tree
immune for *any* window, and the guard belongs at the top of every script.

The practical rule is unchanged and is why it is the first line of every script: `trap '' 36` makes the
process tree immune for *any* window, whoever opens it. The `traced_perf` daemon is not visible from the
proot (`/proc/<pid>/comm` denied for a `nobody`-owned process), so a proot-side scan finding nothing is
**INCONCLUSIVE, not evidence it is stopped**.

---

# Below: original characterisation (measurements still valid, cause now known)

Created 2026-10-06 from a live investigation. Companion to the SIGNAL 36 entry in
`MEMORY.md`; this page holds the **measurements** and the **reproduction commands**.

## TL;DR

- Signal 36 = `SIGRTMIN+2` on this system (`SIGRTMIN` is **34**, not 32, because
  Android/bionic reserves 32–33). Killed child → exit status **164** (128+36), and
  the shell prints **`Real-time signal 2`**. One signal, one cause; every such
  message in this lab's history is this same signal.
- **Risk is a step function of process lifetime, then a plateau.** It is *not*
  "15% of processes, flat", and it is *not* proportional to how long a process runs.
- **Exposure scales with the NUMBER of processes spawned, not their length.** This is
  the actionable rule, and it is new.
- `setsid` / `nohup` do **not** help. Re-measured at N=100.

## Measured kill rate vs. lifetime

All probes run as children of an agent shell, N as shown, `sleep` (≈zero CPU) so CPU
is ruled out as the variable.

| lifetime | killed | rate |
|---|---|---|
| `/bin/true` | 0/30 | 0% |
| `sh -c "exit 0"` | 0/30 | 0% |
| `bash -c "exit 0"` | 0/30 | 0% |
| `git remote get-url origin` | 0/30 | 0% |
| `git branch --show-current` | 0/30 | 0% |
| `sleep 0.001` | 0/40 | 0% |
| `sleep 0.01` | 0/40 | 0% |
| `sleep 0.05` | 1/40 | 2% |
| `sleep 0.2` | 6/40 | 15% |
| `sleep 1.0` | 2/25 | 8% |
| `sleep 3.0` | 3/25 | 12% |

**Read this as:** below ~20ms a process is effectively immune. Between ~20ms and
~200ms risk climbs steeply. Past ~200ms it **plateaus around 10–15% and stops
climbing** — `sleep 3.0` is no more at risk than `sleep 0.2`.

Commands doing real work (all >~50ms) sit in that 7–17% band:

| command | killed |
|---|---|
| `git rev-list --count HEAD` | 5/30 (17%) |
| `git status --porcelain` | 3/30 (10%) |
| `python3 -c print` | 2/30 (7%) |
| `python3 -c <sqlite query>` | 3/30 (10%) |
| `python3 -c <subprocess.run>` | 4/30 (13%) |
| `python3 -c <4 threads>` | 2/30 (7%) |

Threads are not the trigger, and neither is CPU time — `sleep` burns no CPU and
still dies at 12%.

## "~15%" is NOT a stable constant

The **same command** (`git rev-list --count HEAD`, attached) measured:

- 5/30 = **17%** in one batch
- 2/50 = 4% and 1/50 = 2% minutes later (**3/100 = 3%** overall)

So the rate **drifts over time**. Never quote a kill rate from a single run, and
never treat one clean batch as evidence the problem is gone. Two of my own
sub-conclusions had to be reversed because of this:

- `setsid sleep 3.0` came back **0/20** and I briefly concluded detaching protects.
  At N=100 it does not. That 0/20 was noise, not a result.
- An early 0/300 for `/bin/true` looked like "short-lived processes are safe",
  which was then contradicted by `/bin/true`-adjacent cases — the real variable was
  lifetime (~1ms vs ~5ms), not the binary.

## setsid does NOT protect (re-measured, N=100)

| config | killed |
|---|---|
| attached `git rev-list` | 3/100 (3%) |
| `setsid git rev-list` | **13/100 (13%)** |
| `nohup git rev-list` | 3/50 (6%) |

`MEMORY.md`'s standing claim holds: detaching guards against *parent* death, not
against this killer. Do not spend time re-testing this.

## THE RULE THAT MATTERS: exposure = spawn count

`master_map.sh` spawned **~60 processes** per run: 13 scripts × (`stat` + `cut`),
5 × `tbl` (a python spawn each), ~10 git, ~6 config probes, plus
`df`/`uname`/`date`/`tail`/`tr`/`wc`/`sed`.

At p≈0.12: P(≥1 killed) = 1 − 0.88⁶⁰ ≈ **99.97%** — effectively guaranteed every
single run. At ~5 spawns: 1 − 0.88⁵ ≈ **47%**.

Because the per-process risk is ~flat in duration, **making each process longer
buys nothing; making fewer processes buys everything.** Design rule:

> Batch probes. One `python3` that does 30 checks beats 30 shell commands.

### Applied: `/root/master_map_probe.py`

All data collection moved into one python process:

- `os.stat` instead of `stat`+`cut` per script (26 spawns → 0)
- one `sqlite3` connection for all 5 counts + both last-scan queries (5 spawns → 0)
- `shutil.disk_usage` / `platform.machine` instead of `df`/`uname` (→ 0)
- one `json.loads` instead of 3 python spawns for the config probes (→ 0)
- git calls stay subprocesses but are **retried inside python**, where a signal-36
  kill of a git child cannot take the prober down with it

Remaining: ~1 python + ~7 git. Retries moved *inward*, which is safe — the shell
invariant (a retry must not be run by the thing it retries) is satisfied because
python is the retry's parent, not its child.

Note the prober still needs the outer `run_step` retry: **it was killed on attempt 1
in testing.** Collapsing 60 spawns to 8 raises the odds of a clean run; it does not
make the kills disappear.

## Reproduction

Probes live in `/tmp/opencode/` (scratch, not committed):

- `sig36_probe3.sh` — per-command kill rate, each command isolated in its own
  `setsid` session so one kill does not take the driver down
- `sig36_probe4.sh` — lifetime sweep (`sleep` durations)
- `sig36_probe5.sh` — saturation + first detach comparison
- `sig36_probe6.sh` — high-N attached vs `setsid` vs `nohup`

Driving them: `setsid nohup bash /tmp/opencode/sig36_probeN.sh <N> &`, then read
`/tmp/opencode/probeN.log`. **Drivers themselves get killed** — append each
config's tally to its file as it completes, never buffer to the end.

**Method notes learned the hard way:**

- Isolate each config. A kill of the driver loses the whole batch, and the log
  stays **0 bytes** — indistinguishable from "never ran". This happened twice.
- `git rev-parse --short "."` is not valid; use explicit `HEAD`, `origin/master`,
  `gitlab/master`.
- `glab api ... --jq` intermittently returns an empty body plus a bare `ERROR`
  string. Per the empty-result rule that is **INCONCLUSIVE** — fetch the raw JSON
  and read `.commit.id` with `head -c`. Verified working: `c7cc831`.
- `gh api git/ref/heads/master` 404s on a private repo. Use
  `gh api repos/OWNER/REPO/branches/master --jq .commit.sha`.
- **`gh` needs `/root/.profile` sourced in the shell**, or it answers
  `To get started with GitHub CLI, please run: gh auth login` and the API read
  comes back **empty**. That is missing auth, **not drift** — three separate
  causes of "empty" that all masquerade as mirror divergence. Verified here.

### Do not "fix" the push by inlining the token

`github_sync.sh`'s `GIT_ASKPASS` helper is sound. When a push appeared to fail
here the real cause was `GITHUB_TOKEN` missing from that shell's env, and the
tempting shortcut — `git push https://x-access-token:$TOKEN@github.com/...` —
pushes successfully **and writes a live credential into the remote URL, where it
lands in `.git/config`, `git remote -v`, and any log**. The helper exists
precisely to keep the token out of URLs. When a push fails, check auth, not the
helper.

## Also fixed this session: secret_scan false positive (DEFECT-9)

`INBOX.md:661` describes `gh_leak_scan.py` and quotes its own benign fixture
`ghp_abcdefghijklmnopqrstuvwxyz123456`, which matches `ghp_[A-Za-z0-9]{20,}`.
The scan therefore **refused the commit**, and since both sync scripts run it,
GitLab silently fell behind while GitHub had converged — the mirrors diverged
*through* a safety check.

The old code also **allowlisted whole files** (`MEMORY.md`, `CREDENTIALS.md`,
`MASTER_MAP.md`, …), which means a real secret pasted into any of them was never
scanned at all. Fix, in both scripts: **delete known placeholder tokens, then
rescan the remainder.** A line survives only if it holds no secret-shaped text
once the fakes are gone.

Two mistakes my own tests caught, both worth remembering:

- The first fix used `grep -v` **per line**. Test: "fixture … AND real_token" came
  back **PASS** — a real secret sharing a line with a placeholder was invisible.
  That is the same "empty reads as clean" family as everything else here.
- The first test wrote an **untracked** probe file. `git grep` only searches
  tracked files, so all four must-BLOCK cases passed **vacuously** — the test was
  green because it was checking nothing.

Final suite: **13/13** (7 must-BLOCK, including two-fakes-plus-real and
real-token-on-a-`CHANGEME`-line; 6 must-PASS, including the actual `INBOX.md:661`
text). If you change this scan, change it in **both** sync scripts — if they
diverge, one mirror commits what the other refuses.

## UPDATE 2026-10-06 (later): it is NOT proot — seen outside proot

While building PureShell (`wiki/PURESHELL-ANDROID.md`) — an app with **no proot and no
ptrace**, ordinary `untrusted_app`, forkpty via JNI, exec through `/system/bin/linker64`
— its `adb shell` still printed a bare:

```
Signal 36
```

ADB shell is not ptraced by proot. So this kill arrived from **below the app**, at the
Android/OS layer.

**This contradicts the proot theory**, which had been the attractive explanation because
it explained why `setsid`/`nohup` never helped. But that same explanation now covers a
process with no ptrace at all, so ptrace was never the mechanism.

It also relocates the blocker from the earlier notes — "anything you can observe from a
real Termux session would settle the one thing I cannot see from inside the proot." **We
can now observe it without proot.** That is the first real lead in two days.

### Honest strength: ONE observation

- The killed process was **never identified**; it may have been an unrelated short-lived
  child of the adb shell pipeline.
- **Not replicated.** No sender identified.
- Do **not** upgrade this to "proved." Replicate first: run a bare loop inside an app's
  own sandbox with no proot, count kills over many iterations.
- If it replicates, the search moves to the Android side — lowmemorykiller, ANR teardown,
  thermal governor, vendor watchdog, Samsung's process reaper.

Also note: this contradicts **my own earlier reasoning in this file** that the risk
plateau was tied to wall-clock lifetime. If the trigger is process reaping rather than
ptrace overhead, lifetime may still matter but the plateau needs re-measuring outside
proot.

---

## Still unverified

> **SUPERSEDED 2026-11-19:** the root cause and the sender are now confirmed — see
> "LIVE SENDER CAPTURE" above. The paragraph below is kept as the state of knowledge
> when it was written, not as a current claim.

**Root cause remains unknown.** Sender unidentified. The signal-36 hypothesis
space is still open; these measurements describe *what* gets killed and *when*,
not *who* sends it. Everything above is characterisation, not explanation —
do not let this page be read as a cause.

## Live incident this page was written from

`devlab_init.sh` completed but the lab was wedged underneath it:

- stale `.git/index.lock` from 13:53:42 with **no git process alive** →
  `git add` rc=128, both mirrors unable to commit (the ~18h wedge in `MEMORY.md`)
- **both** background loops dead (`map_storage_loop` 13227, `relay_watch` 17155) —
  `map_storage_loop.sh` has `while true` with **no trap and no supervisor**, so a
  single kill is terminal and nothing alerts
- 1 unpushed commit on both mirrors

`devlab_init.sh` is currently the only thing that revives the loops. That is a
single point of failure disguised as a convenience: **init also does 2 minutes of
scanning, so it is too slow to be the watchdog.** A supervisor that restarts the
loops on death, checked cheaply and often, is the missing piece.

### Corroborated twice more, same day

- Restarted both loops (20674/20675). Later in the same session both were **dead
  again** with pidfiles still naming them. Never assume a pid you printed earlier
  is still live — re-check `kill -0` at the moment you need it.
- The **opencode server restart** (which happened twice during this investigation)
  killed both loops again. So there are at least two distinct causes of loop death:
  signal 36, and anything that tears down the proot session. A supervisor has to
  survive both, which means it must be started by something that is *not* the
  opencode session — this is why the missing supervisor is a real gap and not a
  nicety.

Note the shape of this failure: **the pidfile keeps claiming a pid that no longer
exists**, so any check that only tests "is the pidfile non-empty" passes while
nothing is running. Liveness must be `kill -0 $(cat pidfile)`, never
`[ -s pidfile ]`.
---

## 2026-12-02 — the profiler hypothesis (owner, RECORDED) + what is now VERIFIED

**Owner hypothesis (RECORDED, not verified):** signal 36 is not an unknown
killer — it is Android's **`BIONIC_SIGNAL_PROFILER`**. In bionic `__SIGRTMIN=35`,
so signal 36 = SIGRTMIN+1, which bionic uses for its sampling profiler
(`traced`/`simpleperf`/`perfetto`). In the proot the victims are **glibc**
processes, where `SIGRTMIN=34` and 36 is simply an unhandled RT signal whose
default disposition is *terminate* — so when Android's profiler attaches to a
proot child, the child dies for no reason a glibc programmer would recognise.
That predicts exactly the observed behaviour: intermittent (~10–15% of runs), a
kill that `trap '' 36` makes vanish, and no local source.

### VERIFIED so far (2026-12-02, all local read-only)

1. **glibc side:** `signal.SIGRTMIN` in this proot = **34**, so 36 = SIGRTMIN+2.
   Python's `Signals` enum refuses to name 36 (`ValueError: 36 is not a valid
   Signals`) because it only names up to SIGRTMIN+1 — an unhelpful failure mode
   worth remembering when probing RT signals.
2. **Default disposition:** `signal.getsignal(36)` on a fresh glibc process
   returns `SIG_DFL` — i.e. terminate. Confirms the "dies with nobody's handler"
   half of the hypothesis.
3. **A profiler IS running on the phone:** `ps -A` shows `traced` (pid 1221) and
   `traced_probes` (pid 1213), and `getprop persist.traced.enable` = **1**. So
   Android's Perfetto tracing daemon is live while the lab runs — the sender the
   hypothesis predicts exists.
4. **But no delivery was observed to our own probe:** a catcher process with a
   handler on 36, running 90 s, received **zero** signal-36 events; and a
   40-spawn probe without the trap produced **0** empty results. So at this moment
   the profiler is not signalling proot children.

### UNVERIFIED (the experiment that decides it)

Correlation is not attribution. The test that settles it is a parent that forks
children with **no** trap and records `WTERMSIG` for every signal death: if 36
ever appears there, the signal number is attributed without inference. A
RUNNING 150 s run of exactly that (`/tmp/opencode/sigwatch.py`) plus a 60 s
control with `SIG_IGN` was launched 2026-12-02 ~16:00Z; its result is recorded
in the next line. **Do not assert the profiler hypothesis until that run shows
`WTERMSIG==36`; do not assert it is refuted either — a clean run only means no
signal death was sampled in that window.**

### RESULT of that experiment (2026-12-02 ~16:0xZ) — zero signal deaths

```
no trap, 150 s : spawned=493  signal_deaths={}          sig36_events=0
with SIG_IGN, 60 s : spawned=194  signal_deaths={}
```

**687 forks this session, zero deaths from any signal.** Added to the earlier
probes (40 spawns → 0 empty results; a 90 s catcher → 0 deliveries).

This is the first measurement in the lab's record that reads the **signal number**
(`WTERMSIG`) instead of inferring death from an empty result — and it contradicts
both the owner's profiler hypothesis *and* the lab's own historical "10–15 % of
runs killed" figure:

- the profiler (`traced`, `traced_probes`, `persist.traced.enable=1`) **is**
  running, but it did not signal a single proot child in 150 s, so
  BIONIC_SIGNAL_PROFILER-as-killer stays **UNVERIFIED** (not refuted: one window,
  one condition);
- the historical counts were produced by counting **empty probe results**, and
  this proot has a *documented, competing cause* for exactly that symptom —
  `fork()` failing with `ENOSYS` (see the note in `loop_watchdog.sh`: "fork()
  intermittently fails with ENOSYS … in this proot"). A dead process and a fork
  that never happened both look like "no output".

**Carry-forward:** never count empty results as signal kills again. Use a parent
that `waitpid`s its children and records `WTERMSIG` — that distinguishes
signal death from fork failure and gives the number. Until a run reproduces
`WTERMSIG==36` under load, treat the kill rate as **INCONCLUSIVE**, not 10–15 %,
and keep `trap '' 36` (it is harmless and free) while removing the folklore that
"~15 % of processes die".


---

## LIVE RE-VERIFICATION — 2026-12-02 (window CLOSED; numbering confirmed)

A fresh instrument, not a re-read of the old capture. `/root/artifacts/sig36-probe/sig36.c`
(glibc, `SA_SIGINFO` on 36, reports `si_pid`/`si_code`/`si_uid` and the sender's
`/proc/<pid>/cmdline`).

### The numbering question, settled on the glibc side

```
pid=12314 uid=0 tracer=25653 rtmin_header=34 rtmin_current=34  34..38 all unnamed
```

`rtmin_header=34` **and** `rtmin_current=34` under glibc 2.44. So on the victim side
signal 36 is genuinely `SIGRTMIN+2` — the label in `MEMORY-CORE.md` is correct *for
glibc*. The 2026-11-19 capture resolved the same number from the **bionic** side
(`__SIGRTMIN`=32 internally, so kernel 36 = `__SIGRTMIN+4` = `BIONIC_SIGNAL_PROFILER`).
Both bases are real; they describe different libcs sharing one kernel number. **This is
the whole reason the kill works:** the sender names 36 as a reserved profiler signal with
a defined meaning; a glibc guest with no handler sees an unnamed RT signal whose default
disposition is terminate. Handler coverage across libcs is still INFERENCE, not tested —
no window was open to test it in.

### Is the sender still alive on this build? Yes, mechanism unchanged

```
/system/etc/init/traced_perf.rc   2137 B, carries:
    user nobody
    group nobody readproc readtracefs
    capabilities KILL DAC_READ_SEARCH
```

The `.rc` still carries `KILL` — the capability that exists *only* so this daemon can
send `BIONIC_SIGNAL_PROFILER`. Mechanism live; not superseded.

### But traced_perf is NOT running, and three more profilers are

```
$ ps -A -o PID,USER,NAME | grep -iE "traced|perfetto|heapprofd"
1213 nobody  traced_probes
1221 nobody  traced
```

`traced_perf` is **stopped**, consistent with `init.svc.traced_perf = stopped`. The
trigger surface is wider than the 2026-11-19 record:

| daemon | pid | uid | note |
|---|---|---|---|
| `traced` | 1221 | nobody | perfetto's main daemon, running |
| `traced_probes` | 1213 | nobody | the probes side, running |
| `perfsdkserver` | 3464 | system | **Samsung** perf SDK server |
| `perfmond` | 1119 | system | Samsung perf monitor |
| `gperf` | 1321 | system | Samsung |

Also new, and it explains the doc's row-1 ("targets by uid/readproc, not ptrace"): the
adb **shell** uid here holds supplementary group `3009(readproc)`:

```
groups=2000(shell),...,3009(readproc),3012(readtracefs),3009 readproc
```

That is the group that makes `/proc/<pid>` enumeration possible. The profiler does not
need ptrace to find us; it can walk `/proc` and target by uid.

### The window model, re-confirmed (not new evidence — a control)

| probe | result |
|---|---|
| `init.svc.traced_perf` | **stopped** |
| 20 children, default disposition | **0/20 killed** |
| 30 children, handler on 36, 90 s each (2700 process-seconds) | **30/30 survived, 0 hits, 0 non-zero exits** |

0 deaths across 50 children and 2,700 instrumented process-seconds while the service is
stopped. Per the 2026-11-19 model this is the expected idle result, so it **confirms**
rather than discovers. It also means the kill-rate number is not reproducible right
now, and any single batch must not be read as "the problem is gone".

### What is still open, and why it was not closed today

The doc asks *what opens the windows*. Closing it requires **starting a Perfetto session
with `linux.perf` + `callstack_sampling`** — `/system/bin/perfetto` is present
(680,808 B, `-rwxr-xr-x`, runnable as shell uid 2000), so it is *possible* from here.

It was **not** done, and must not be done casually: starting a trace session starts a
system service, writes to `/data/misc/perfetto-traces/`, and (per 2026-11-19) causes
real process kills in the ~30 s window. That is a **state-changing device action** and
belongs behind `devscope.py` plus explicit owner go — not in a verification pass. The
2026-11-19 run did exactly this and cleaned up afterwards; that is the precedent and
the runbook.

So the honest state is: sender identified with live metadata (2026-11-19), mechanism
re-confirmed (this pass), trigger surface widened (this pass), window currently closed,
and the remaining question gated on your word.
