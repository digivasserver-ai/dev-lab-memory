# SIGNAL-36 — killer characterisation and the spawn-count rule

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