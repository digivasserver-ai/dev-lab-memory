# MEMORY — long-term facts (AI continuous memory)

Updated: 2026-10-07 00:5xZ | owner: digivas.server@gmail.com | SOLE FOCUS: MCP-audit revenue → GO-TO-MARKET-MCP-AUDIT.md

## LATEST ACHIEVEMENTS (2026-10-06/07)

### Webhook Runner + Digivas connector (2026-10-07)
- **`/root/webhook-runner/`** — the `:8322` stub is now a real script runner: Bearer-token auth, `{code}` → `scripts/`|`automations/` under strict `[A-Za-z0-9_-]+`, subprocess stdout/stderr/exit-code capture, per-run timeout, audit trail in `runs.jsonl`. 6 scripts + 2 automations (`health sync backup adb-devices endpoint sessions` / `status nightly`). Async via `?wait=false` → HTTP 202 + `run_id`.
- **Deck served on the LAN** at `GET /presentation` (no token — one hardcoded file, so no static traversal). Source: `/root/webhook-runner/PRESENTATION.html` (Google Fonts, 10 slides) + `PRESENTATION.md`.
- **Webhook-runner connector in the Digivas Homelab APK** (`dev.digivas.homelab`): home-screen card, wired into the List/Test/Configure connector menus. On device it reads `HTTP/1.0 401 Unauthorized`, green — summary **14/17 → 15/17**.
  - **Rule learned: a network probe must run in a child process.** `snapshot()` is called from `render()` on the UI thread, so a Kotlin socket throws `NetworkOnMainThreadException`. The check now runs under `sh` via `nc` (device has `/system/bin/nc`, **no curl/wget**).
  - **401 is the right health signal** for a token-gated endpoint — proves the server is live without shipping the bearer token inside an APK.
- **`build_apk.sh` keystore moved out of `$BUILD`** (was `rm -rf`'d every build → every rebuild failed `INSTALL_FAILED_UPDATE_INCOMPATIBLE`). Now `${APK_KEYSTORE:-$PROJ/debug.keystore}`.
- **NEW OPEN DEFECTS — see PLAYBOOK:** DEFECT-11 `storage` card false-green (prints `df: '/root': No such file` with a green dot), DEFECT-12 `heartbeat`/`adb endpoint` can never work (app uid cannot read `/root`), DEFECT-13 `stop.sh` `pkill -f` self-matches its own wrapper shell.
- **Architectural read:** the app can reach *device* state but never *lab* files. The webhook runner is the bridge — ask the proot over HTTP instead of trying to read its filesystem.

### UpgradeAll Contributions — 4 PRs Open
- **PR #213 (UpgradeAll-rules)**: IzzyOnDroid F-Droid hub rule — JSON only, uses existing FDroidProvider
- **PR #528 (UpgradeAll)**: Signal-36 CI guard — `trap '' 36` on Gradle debug/release builds
- **PR #529 (UpgradeAll)**: ARM build docs + x86_64 cross-compile workflow — `docs/ARM_BUILD.md` + `.github/workflows/android-x86_64.yml`
- **PR #529 (UpgradeAll-rules)**: Same PR includes IzzyOnDroid rule

### Signal-36 Fully Resolved
- Root cause: `traced_perf` (BIONIC_SIGNAL_PROFILER) sends signal 36
- Fix: `trap '' 36` — SIG_IGN inherited across fork+exec, cannot be reset by children
- Verified: 0/300 kills with trap vs 10-15% without
- 10 wrappers in `/root/` (cargo, rustc, rustup, gcc, bash, sh, xargs)
- `.profile.d/arm-build.sh` auto-loads on login

### ARM Build Stack Verified
| Component | Status |
|---|---|
| Kotlin/Java (Gradle) | ✅ `:core-utils:compileDebugKotlin` SUCCESS |
| aapt2 (ARM64) | ✅ Termux native 2.20-android-16.0.0_r4 |
| Simple Rust crates | ✅ `cargo build --target aarch64-linux-android` |
| Complex Rust crates | ⚠️ Blocked: NDK cross-compilers are x86_64 binaries |
| CI cross-compile | ✅ cargo-ndk on x86_64 GitHub Actions builds all 3 ABIs |

### ARM Build Environment Ready
- `/root/arm-build-env.sh` — full proot environment
- `/root/termux-arm-build.sh` — Termux app environment
- `/root/.profile.d/arm-build.sh` — auto-loads on login
- 10 signal-36 protected wrappers in `/root/`

### Cloned reference repos (added 2026-10-08)
- `/root/Awesome-Android-Reverse-Engineering` — docs-only Android RE awesome-list (upstream `user1342`, MIT, `main` @ `0ade43d`, cloned over HTTPS because **this proot has no `ssh` binary**; an `ssh` remote records the original URL).
- Refresh: `cd /root/Awesome-Android-Reverse-Engineering && git pull origin main`. No watcher by design (static list, not a service).
- Tracked in MASTER_MAP.md `## 3b. Reference repos`, generated from `REF_REPOS` in `/root/master_map_probe.py`. Owner doc: `wiki/ANDROID-RE-REFERENCES.md` (also records which RE tools are actually installable here — JADX/Apktool/Ghidra/Frida are NOT installed; Java 17 + aapt2 are present).

---

## CURRENT STATE (read this first — 2026-10-04 20:5xZ)

## CURRENT STATE (read this first — 2026-10-04 20:5xZ)
- **Cross-tab note (2026-10-04):** two opencode tabs run side by side in this Termux. Sessions cannot message each other directly; shared state is the memory repo (audit.jsonl, MEMORY.md, sessions/LATEST.md, INBOX.md). Each side can leave a note in `dev-lab-memory/INBOX.md` for the other.
- **SIGNAL 36 — RISK IS A FUNCTION OF PROCESS LIFETIME, AND EXPOSURE = SPAWN COUNT (measured 2026-10-06).** Full measurements + reproduction: `wiki/SIGNAL-36.md`. This **refines** the 2026-10-04 entry below; it does not replace it (SIGRTMIN=34, naming, "no freeze event" all still stand). Three corrections to the old model: **(1) It is not "~15%, flat".** Rate vs. lifetime: `sleep 0.001`/`0.01` → **0/40**; `0.05` → 1/40; `0.2` → 6/40 (15%); `1.0` → 8%; `3.0` → **12%**. So risk is **effectively zero below ~20ms**, climbs steeply between ~20ms and ~200ms, then **PLATEAUS at ~10-15% and stops climbing** — `sleep 3.0` is no more at risk than `sleep 0.2`. Under ~20ms a process is immune, which is why `/bin/true`, `sh -c`, `bash -c`, `git branch` and `git remote get-url` all measured **0/30** while `git rev-list`/`git status`/every `python3` measured 7-17%. **CPU is not the variable** — `sleep` burns none and still dies; **threads are not the variable** either (4-thread python 7%). **(2) "~15%" is NOT a stable constant — the rate DRIFTS OVER TIME.** The same `git rev-list --count HEAD` measured **17%** (5/30) and then **3%** (3/100) minutes later. Never quote a rate from one run; never read a clean batch as "fixed". This forced me to reverse two of my own conclusions: a `setsid sleep 3.0` batch came back 0/20 and I concluded detaching protected — at N=100 it does not. **(3) `setsid`/`nohup` still do NOT help — re-measured N=100: attached 3/100, `setsid` 13/100, `nohup` 3/50.** Detaching is if anything worse. Confirmed still live on 2026-10-06 (killed my own `sleep 5` ×3, one probe driver, and the first run of the new prober). **THE ACTIONABLE NEW RULE: exposure scales with the NUMBER of processes spawned, not their length — so making a process longer buys nothing and making fewer processes buys everything.** `master_map.sh` spawned **~60** per run (13 scripts × stat+cut, 5 × `tbl`, ~10 git, ~6 config probes, df/uname/date/tail/tr/wc) → P(≥1 killed) = 1-0.88⁶⁰ ≈ **99.97%, i.e. a guaranteed failure every run.** Collapsed into `/root/master_map_probe.py`: one python process (os.stat, one sqlite3 conn, one json.loads, shutil.disk_usage) + ~7 git calls retried *inside* python, where a killed git child cannot take the prober down. ~60 spawns → ~8. The prober still needs the outer `run_step` retry — **it was killed on attempt 1 in testing**; fewer spawns raise the odds, they do not remove the kills. Design rule: **batch probes — one python doing 30 checks beats 30 shell commands.** Root cause still **UNVERIFIED**; the sender is still unidentified and nothing here explains *who* sends it.
- **THE BACKGROUND LOOPS HAVE NO SUPERVISOR — BOTH WERE DEAD AND NOTHING ALERTED (found 2026-10-06).** `map_storage_loop.sh` is `while true; do ...; sleep 1800; done` with **no trap, no restart, no parent that checks**. So a single signal-36 kill of the loop is **terminal and silent** — and its children dying does not stop the loop, only the loop itself dying does. Live state found: **`map_storage_loop` (13227) AND `relay_watch` (17155) both dead**, `map_storage_loop.out`'s last line being `Real-time signal 2` on its `master_map.sh` child, while the lab still *looked* healthy: pages current, `Everything up-to-date`, exit 0 from every script. **A dead loop is the quietest failure in this lab because every check that asks "did the last step work?" still passes — nothing asks "is anything scheduled at all?"** The only thing that revives them is **`devlab_init.sh`, which is a single point of failure disguised as a convenience: it also performs ~2 minutes of scanning, so it is far too slow to be the watchdog, and it only runs when a human says "Dev-Lab-init".** Missing piece: a cheap, frequent supervisor that restarts either loop on death and logs the restart (liveness = pidfile pid responds to `kill -0`, the same check `devlab_init.sh` already does inline). Do not treat "pages are fresh" as evidence the loop is running — a scan started by hand leaves the same trace.
- **RESOLVED 2026-10-07 — THE SUPERVISOR THE ENTRY ABOVE ASKED FOR NOW EXISTS.** `loop_watchdog.sh` was rewritten from 2 hard-coded loops to a 7-entry `SVC_TABLE` covering mapper, relay, `hc_loop`, `endpoint_sync`, `autoconnect`, `inbox_watch` and `devlab_watch` — every long-lived service except itself. Liveness is detected by **pattern** (`pgrep -f` on the launch path), not pidfile, because three of them have no pidfile at all and DEFECT-16 showed a pidfile can be deleted while its process lives on; per-service backoff stops a dead-on-arrival service from storming (`hc_loop` capped at 300s so a broken heartbeat cannot spam healthchecks.io). **Verified by killing a live service and watching it return** (killed 12388 → `DOWN` 23:30:03 → `restarted OK (pid 27255)` 23:30:06), then killing it *again* inside the backoff window and watching the watchdog refuse (held `DOWN` until 23:31:07, 64s after the last attempt). `loop_watchdog.sh --status` now prints every service with its pid plus an `N/7 up` summary — **that is the cheap frequent check this entry said was missing, and it is the only thing here that answers *"is anything scheduled at all?"***. Still open: nothing supervises the watchdog itself, and `boot_tasks.sh` restores only the mapper on a cold boot. See `PLAYBOOK` DEFECT-15/DEFECT-16 and the *"Supervision extended from 2 to 7 services"* table.
- **SIGNAL 36 ROOT CAUSE FOUND (2026-10-06): it is `BIONIC_SIGNAL_PROFILER`, sent by `traced_perf`, Android's platform profiler. PROTECTING THE SIGNAL REMOVES THE KILLS.** This **resolves** the lab's single biggest open problem and **supersedes every earlier hypothesis**, including the proot theory and my own "outside proot" correction below — those measurements were right, the cause is now known. Chain: bionic `libc/platform/bionic/reserved_signals.h` reserves `36 (__SIGRTMIN + 4) "platform profilers (heapprofd, traced_perf)"`, and the device's own `/system/etc/init/traced_perf.rc` says **"# KILL capability for sending BIONIC_SIGNAL_PROFILER."** with `capabilities KILL DAC_READ_SEARCH`. `traced_perf` was RUNNING on the S24 FE (pid 8285, parent init). It signals a process to walk its stacks; **the default disposition of a real-time signal is TERMINATE**, so every native child we spawn — `git`, `python3`, `busybox`, `sleep`, RPM scriptlets — **dies on receipt** and bash prints `128+36=164` / "Real-time signal 2". **PROOF, N=40 per row, identical commands, only the disposition differing:** `sleep 0.2` default **3/40 (8%)** vs `trap '' 36` **0/40**; `git rev-list` default **2/40 (5%)** vs IGNORE **0/40**; `python3 -c print` default **5/40 (12%)** vs IGNORE **1/40 (2%)**. **Aggregate 10/240 default → 1/240 protected.** This retro-explains everything: not proot-specific (targets by uid/`readproc`, not ptrace); `setsid`/`nohup` never help (profiler is not the parent); sub-20ms immunity (finish before a window opens); the lifetime plateau (being alive long enough is what matters); rate drift (windows come and go); and why the 2026-10-04 handler test saw ZERO catches (the handler was on the PARENT; the CHILDREN had none and died). **THE FIX IS ONE LINE PER SCRIPT:** `trap '' 36` — because `SIG_IGN` is inherited across fork+exec and, unlike any other disposition, **cannot be reset by the child**, so one `trap` in a parent protects every descendant it spawns; `sigprocmask(SIG_BLOCK, {36})` also survives exec. **Honest limits:** the residual 1/40 may be noise at n=40; we proved *protection* removes the kills but did not trace the live kill, so `traced_perf` is identified from AOSP source + the device's init script + the process running; and `persist.traced_perf.enable` and `traced.lazy.traced_perf` both read EMPTY while the daemon runs, which the rc logic says should not happen — unexplained, possibly a Samsung start path. Full detail + verification commands in `wiki/SIGNAL-36.md`.
- **SIGNAL 36 IS *NOT* A PROOT/PTRACE ARTEFACT — it was observed OUTSIDE proot (2026-10-06).** **SUPERSEDED BY THE ROOT CAUSE ABOVE (`traced_perf`) — kept because the reasoning is still how the profiler was found, but the proot theory is now known wrong.** This **CONTRADICTS** the proot hypothesis recorded in the 2026-10-04 entry below, and that entry's "~15% of short-lived processes in this proot" framing is now suspect on its mechanism (not its measurements). **Evidence:** while debugging PureShell (see `wiki/PURESHELL-ANDROID.md`) an app was built with **no proot and no ptrace anywhere** — an ordinary Kotlin/Java APK, forkpty via JNI, exec through `/system/bin/linker64`, running as `untrusted_app` in its own sandbox. Its `adb shell` still printed a bare **`Signal 36`**. ADB shell is not ptraced by proot, so this is a kill delivered from **below the app, at the Android/OS layer**. **Why this matters:** the whole proot theory was attractive because it explained `setsid`/`nohup` never helping (they guard against parent death, and proot was never the parent) — but the same explanation now applies to a process with **no ptrace at all**. It also relocates the one thing earlier notes called unobtainable: "host-side evidence on signal 36 … anything you can observe from a real Termux session would settle the one thing I cannot see from inside the proot." **We can now observe it without proot, which is the first real lead on this in two days.** **HONEST STRENGTH: ONE observation.** The killed process was never identified and it may have been an unrelated short-lived child of the adb shell pipeline; it has NOT been replicated, and no sender has been identified. Do not upgrade this to "proved" — replicate it first (e.g. run a bare loop in an app's own sandbox with no proot and count kills over many iterations). If it replicates, the proot theory is dead and the search moves to the Android side: lowmemorykiller, ANR/`SIGRTMIN` teardown, thermal governor, vendor watchdog, or Samsung's process-reaper.
- **ANDROID APPS CAN BE BUILT ON THIS ARM PHONE — `aapt2` WAS THE ONLY BARRIER (2026-10-06).** Every Linux host tool Google ships for Android is **x86-64** (build-tools `aapt2`, NDK, cmake, emulator, skiaparser all want `/lib64/ld-linux-x86-64.so.2`). On our aarch64 device that dies as `cannot execute: required file not found`, which Gradle reports as the misleading **`AAPT2 Daemon startup failed`**. **proot cannot fix this — proot translates syscalls and paths, NOT cpu instructions.** The fix: Termux ships an aarch64 `aapt2` built for API 36 (`packages.termux.dev/.../main/a/aapt2/aapt2_16.0.0.4-2_aarch64.deb`); install it into the Termux prefix and set **`android.aapt2FromMavenOverride=/data/data/com.termux/files/usr/bin/aapt2`**. It works because **Gradle already runs on Termux's bionic JVM**, so a bionic aapt2 execs where an x86-64 one never could — verified `aapt2 version` = `2.20-android-16.0.0_r4`. **This unblocks ARM Android builds generally because `aapt2` is the ONLY native binary in the chain — `d8`, `r8`, `zipalign`, `apksigner` are all Java.** Also drop androidx if you can: `appcompat` pulls AAR resource compilation which needs aapt2 too; PureShell needs neither and builds to **1.4 MB**. Full recipe, plus how to build a JNI `.so` with Termux clang and **skip the NDK entirely**, is in `wiki/PURESHELL-ANDROID.md`.
- **A REAL LINUX *KERNEL* IS UNREACHABLE ON THIS PHONE WITHOUT ROOT — verified, not guessed (2026-10-06).** The four requirements (real kernel / not simulated / off-device / no root) can only be met by hardware virtualisation, and **both doors are shut by Samsung**: `/dev/kvm` EXISTS and is even mode `crw-rw-rw-`, but **`dd if=/dev/kvm` as uid 2000 returns Permission denied** — the block is **SELinux** (context `u:object_r:kvm_device:s0`), not file permissions, so the world-writable bit is irrelevant. There is **no `VirtualizationService`** in `service list` (437 entries, 0 matches), no AVF/crosvm props, and Samsung **removed the AOSP Terminal app**; only `com.android.virtualmachine.res` (APEX resources) remains. **Shizuku does not help — it runs as uid 2000, the same already-denied domain.** Corollary worth not re-deriving: **a storage partition achieves nothing** — Android's permission model is per-app, not per-directory, so where the bytes live grants nothing; and we already have **151 GB free** on a 224 GB `/data`. **Nothing in this work touches Knox:** the warranty bit changes only on bootloader unlock / root / custom firmware, NOT on self-built APKs, shell binaries, or wireless ADB — confirmed intact (`ro.boot.knoxvbm` empty, `verifiedbootstate=green`).
- **SIGNAL 36 — MEASURED, not the "freeze" (2026-10-04).** Our single biggest operational fact. Container probes: kernel `6.17.0-PRoot-Distro`, `/.dockerenv` absent, `/run/.containerenv` absent, **`/proc/1/cgroup` absent and `/proc/1/comm` does not exist** → userspace PRoot container, no PID 1, no hypervisor layer, NOT Docker/Podman. Experiments: (a) catch handlers installed for signals 34–39, ran 60s → **zero catches**; (b) 40 short-lived children → **6/40 (15%) killed by signal 36, 34/40 clean**, and the killed ones left **empty stderr** (no partial output); (c) one long-lived process survived 60s / 5703 iterations unharmed. **Conclusions: there is no "freeze" event — a background killer hits short-lived processes at a roughly constant ~15% rate.** Everything we filed as "the freeze" is that one thing: git helpers SIGINT, RPM scriptlets dying mid-transaction, `bg.sh` itself dying, `Real-time signal 2` on `sleep`. **`setsid`/`nohup` can never fix it** — detaching guards against *parent* death, not against a killer targeting short-lived processes; that is why detached jobs still vanish. **RESOLVED 2026-10-04, removes a false contradiction:** `SIGRTMIN` on this system is **34, not 32** (Android/bionic reserves 32-33), so the naming table is 34="Real-time signal 0" (SIGRTMIN+0), 35="+1", **36="Real-time signal 2" (SIGRTMIN+2)**, 38="+4". Verified: `kill -36 $$` → exit status **164** *and* the shell prints **"Real-time signal 2"**; `kill -34 $$` → 162 / "Real-time signal 0". **So every "Real-time signal 2" message we have ever seen — RPM's, git's, bash's — was signal 36 all along.** One signal, one cause; there is no second RT signal and no numbering discrepancy. (Do not re-raise this as an inconsistency.) Our handler loop covered 34-39 and so did cover 36, which is why the "zero catches" result stands.
- **STALE `.git/index.lock` IS THE CONSEQUENCE OF SIGNAL 36 THAT ALMOST COST US EVERYTHING (found 2026-10-06).** Signal 36 does not only make processes exit 164 — when it lands mid-`git add`/`commit`, the lock file **outlives the killed process**. git then refuses every later add/commit with `Unable to create '.git/index.lock': File exists` **permanently**, and `push_retry` cannot help because a stale lock is not transient, it is a hard blocker that every retry reproduces. Measured damage: a lock written `2026-10-05 18:04` wedged **both** mirrors until `2026-10-06 12:0xZ` — **~18h**, dropping scans **158–162**, and **nothing alerted**: each run still printed `Everything up-to-date` and exited **0**, because `commit_all`'s return value was never checked, so a failed commit fell through to a push of an unchanged tree. That is the `rc=0`-over-failure family again, one level deeper: *the wedge is silent, not noisy*. **Fixed in both `github_sync.sh` + `gitlab_sync.sh`:** (1) `clear_stale_lock` runs before every add and removes the lock **iff no process whose `comm` is `git`/`git-*` is alive** — no git at all + a lock present means the owner was killed, so it is abandoned by definition; (2) a failed `commit_all` is now **fatal** (was ignored); (3) `commit_all` retries 3× and, critically, **distinguishes `git diff --cached --quiet` rc 0 (nothing staged) from rc 1 (real differences) from rc>1 (killed/failed)** — a killed diff exits 164, which a careless caller reads as "no changes" and skips a real commit. **Two wrong turns, both caught by testing, both worth remembering:** first I gated clearing on age>120s, which made a *fresh* wedge look live for two minutes so every retry inside that window failed — the age gate is only a 5s grace period against catching a normal git mid-exit; second I probed liveness with `ps -eo cmd | grep -w git`, which matches **any shell whose arguments contain the word "git"** — including the agent's own command line and the grep itself — so the guard refused to act when it should. Use `ps -eo pid,comm` (executable name), never `-eo cmd`. Verified by direct test: an 18h-old lock is cleared, an 18h-old lock with a live process named `git` is preserved.
- **Signal 36 also TRUNCATES whatever a killed process was writing (found 2026-10-06, the reason a page can be 21 bytes).** **UPDATED 2026-10-06 with the damage this actually caused:** my first fix covered only the three generated *pages*. It did **not** cover `sessions/terminal_*.md`, which was still written with a plain `open(tmd,"w")`, nor the `cp -a` of `/root/sessions/` into the repo — and a plain `cp` truncates the destination *first*. So a kill mid-copy left the repo copy at **0 bytes** while `/root/sessions` was intact, and the next unconditional `git add -A` **committed the destruction to both mirrors**: `sessions/terminal_138_20261004_170934.md` shipped as 0 bytes (git object 1625 → 0). `git checkout --` did not bring it back, because the *index* held the empty blob `e69de29` — the restore had to come from an older commit. Two files were affected (`terminal_138`, `terminal_80`); both restored and verified byte-identical to source. **So the real rule is wider than "write pages atomically": every write to a file that git tracks — including every copy into the repo — must be tmp-then-rename.** A committed 0-byte file is the worst outcome in this lab, because it is invisible, it is on both mirrors, and the normal recovery command does not work. Every generator in this lab wrote its output with a plain redirect/truncate (`} > "$OUT"`, `open(md,"w")`). When signal 36 lands mid-write, the file survives with only the bytes already flushed: `/root/MASTER_MAP.md` — the one-page entry point read on every session load — was found as **21 bytes**, literally just its own title, because `master_map.sh` was killed during the loop's run. Same exposure for `STORAGE_MAP.md` and `sessions/LATEST.md` (both written by the python heredoc in `map_storage.sh`). **Rule: every generated page is now written tmp-then-`mv`/`os.replace`, never in place** — atomic on the same filesystem, so the worst case is a missing new page instead of a corrupt live one. In python use `tempfile.mkstemp` in the target directory + `os.replace`, **and `os.chmod(tmp, 0o644)`**: `mkstemp` creates 0600, so without the chmod the atomic version silently hides the page from anything not running as root. Also note `map_storage.sh` copies `/root/sessions/` into the memory repo with `cp -ra` and signal 36 hit that child too — the repo copy can lag a scan; the atomic fix protects the pages, not that copy.
- **Verification rule that follows from signal 36 (2026-10-04, added after tab A and I each got burned): an EMPTY result is INCONCLUSIVE, never a match.** Measured: `git ls-remote origin refs/heads/master` returned an **empty string with no error and no non-zero exit** for both remotes, purely because the call was killed. A naive check reads that as "no remote" or "nothing to compare" and quietly passes; worse, it can be misread as agreement. **So: (1) `ls-remote` output must be non-empty AND parse as a 40-hex sha, or the check has not happened; (2) an empty or unparseable REST API body is likewise inconclusive — retry, and if it is still empty, report INCONCLUSIVE rather than DRIFT or OK; (3) confirm mirrors by comparing the API sha against local HEAD, and say which method produced the number.** Do not trust a verification method that can return nothing without complaining. Same family as `rc=0` over a failed push and the dead `push failed` branch in the sync scripts.
- **The retry loop must live in the PARENT shell, not a command substitution (found 2026-10-04, evidence, not theory).** My first version of `push_retry` was called as `_push_out=$(push_retry "git push ...")`. That runs the retry loop inside a **subshell** — so when signal 36 killed the push, it killed the *retry loop too*, and the whole retry was lost with it. Observed exactly: two `push_retry: rc=...` attempt lines, then no third, and `push failed (rc=164)` — because the subshell itself died and the substitution returned 164 with empty output. **A retry cannot survive being run by the thing it is retrying.** Call sites now run `push_retry ... >/tmp/_pr.out 2>/tmp/_pr.err || _rc=$?` in the current shell. Related second bug found by test: the success path did `return 0` **without printing `$_o`**, so every caller printed a blank line and a genuinely successful push looked like it produced no output. Both fixed; verified — blank lines now 0.
- **Sync order matters (2026-10-04): run `github_sync.sh` FIRST and `gitlab_sync.sh` LAST.** Each script creates its own audit commit and pushes only to its own remote, so syncing GitLab first guarantees GitLab ends up behind — that is a self-inflicted drift, not a real fault. Separately, both sync scripts had `if $GIT_AUTHOR push ... | tail -5; then`, which tests **`tail`'s** exit status (always 0); the `push failed` branch was **dead code**, and gitlab's then compared against a stale remote-tracking ref and logged `"result":"ok"` while behind. **Fixed in both** (capture output then test the real rc; `push_retry` with 3 attempts; the final post-audit push is now checked and exits 1 loudly). Backups: `*.bak-20261004`.
  **STILL UNVERIFIED: who sends it** (arrives uncatchable and unlogged, sender invisible from inside the proot; candidates I cannot separate: PRoot/Android layer, OOM-adjacent reaper, Termux-side supervisor). Settling it needs `dmesg` or host-side process watching — a real Termux session. **Lab-wide rule that follows: long-lived single processes are reliable, short-lived ones are not; anything that must complete gets a retry loop, writes to a log, and NEVER trusts its own exit code.** This is the mechanism behind the "rc=0 but the push failed" bug class (`memory_sync.sh`, `savepoint.sh`, the sync scripts) and the tag-drift trap.
- **memory_sync fix (2026-10-04):** its config check false-alarmed "config wiring broken" because `json.loads` rejected control chars/trailing commas in opencode.jsonc. Patched /root/memory_sync.sh to strip both; now reports 5 instructions, 14 references, 0 missing. Also: GitLab `--tags` push prints a benign "tag already exists" rejection; GitHub occasionally logs `remote-https died of signal 36` on a follow-up tag push while the branch push succeeds.
- **Relink lesson (2026-10-04, invariant 11 in wiki/REINIT.md):** re-linking wireless debugging leaves TWO adb transports (stale `adb-<serial>._adb-tls-connect._tcp` mDNS + fresh `IP:port`), so every unpinned `adb` call dies with `more than one device/emulator` — silently when piped. Fix: `adb disconnect adb-<serial>._adb-tls-connect._tcp`. The relink **also kills the Shizuku hold session**; recovery is disconnect → `shizuku_up.sh` → verify with a real `rish -c id` (never `ps`, never `service check`).
- **Relink lesson, second half (2026-10-05):** the port also *rotates* — the same re-link that leaves two transports hands out a new `IP:port` each time (observed 38593 → 44207 → 38459 in one session), and `adb -s R5CY63RDARF` does **not** resolve because the phone is exposed under its mDNS transport name, not `ro.serialno`. So neither a hardcoded address nor the serial works; pin by **product string** (`product:r12s` = SM-S721B, `product:DVB99OB` = TV). `/root/adb_main.sh` does this and is the default `$ADB`. Corollary for the two-device case: `adb -s <serial>` and bare `adb get-state` are both unsafe whenever a second device is on ADB — see "Device mix-up".
- **ADB AUTHORISATION CAN BE REVOKED, NOT JUST ROTATED (2026-10-24) — a third failure mode, different from both relink lessons above.** Distinguishing symptom: `adb mdns services` still advertises the phone's `_adb-tls-connect._tcp` service on the **same** port, `adb devices` is empty, and the app side fails with `SSLV3_ALERT_CERTIFICATE_UNKNOWN`. A *rotated* port shows a new number; a *revoked* authorisation keeps the same number and refuses the TLS handshake, so we never reach the RSA-authorisation stage — which is why no `unauthorized` entry ever appears, and that absence is the tell. Recovery is **re-pairing, not reconnecting**: open Wireless debugging → *Pair device with pairing code*. Android then advertises `_adb-tls-pairing._tcp`, visible **only while the dialog is open** (~60s) — check `adb mdns services | grep pairing` *before* asking for the code, and note the pairing port and the connect port are different numbers. Then `adb pair <ip>:<pair-port> <6-digit>`, then `adb connect <ip>:<connect-port>`. Verified end to end 2026-10-24: paired → connected `192.168.1.23:37689` → `/root/shizuku_up.sh` started `shizuku_server` → `rish -c id` returned `uid=2000(shell)`. Two traps: `adb pair` answering `protocol fault (couldn't read status message): Success` is an **ambiguous failure**, not success — the subsequent `adb connect` is refused anyway; and never accept "connected" from a human's word, `/root/adb_main.sh devices -l` must print a `product:r12s` line first.
- **Control centre direction (user, 2026-10-04):** one app holding the functions currently spread across several, instead of N apps open at once. Note: `wiki/CONTROL-CENTER.md`. Not started. Hard constraint: the consolidated app is still its own uid, so every absorbed capability must route through rish/Shizuku or the `:8399` endpoint — it cannot read `/root`. Closest existing seed is `/root/apksrc/` (card launcher); UniHub is the worked APK-with-a-service precedent.
- **M3 has no AI-doable work left** (2026-10-04): pricing sign-off, Partner Center verification, outreach sending and Marketplace enrollment are all user gates. M2 assets are built and published. The control-centre direction therefore competes for time the AI has not queued, but the SOLE FOCUS directive stands until the user changes it.
- Dev lab = one memory repo mirrored to two private remotes: **GitHub** `digivasserver-ai/dev-lab-memory` (remote `origin`) and **GitLab** `digivas.server/dev-lab-memory` (remote `gitlab`). Both auto-pushed every 30min by the loop; `savepoint.sh` pushes with the `savepoint-<ts>` tag.
- **Mega** is the byte store (1.7G/25G, folder /Tumbleweed-Dev-Lab). **Nutstore is parked** — auth 401 and the client is a tray GUI that cannot start headless (no DISPLAY, no Xvfb). Do not spend time on it.
- Memory integration wiring: opencode loads 5 instruction files (MEMORY.md, MASTER_MAP.md, DEV-PAPERS.md, live STORAGE_MAP.md, live sessions/LATEST.md) and 14 on-demand references. Keep it that way; `/root/memory_sync.sh` ("memory sync") verifies and repairs it.
- Credentials are **free and disposable by policy** — never treat a key as an asset to defend. One source of truth: `/root/.profile`. `chmod 600` is NOT enforced in this proot (verified: `nobody` read a 600 root file), so perms are cosmetic; the fix is a swap, not a lock. See CREDENTIALS.md.
- Live map of everything: MASTER_MAP.md (generated by /root/master_map.sh). Visual: SPIDER_MAP.md.
- Original data post: wiki/POST-TUMBLEWEED.md — openSUSE media, container/VM build artifacts, distrobuilder recipe, extract study. Still the origin of this lab; see its "Where this stands now" section.
- **ADB connected** to SM-S721B (Android 16, Exynos 2400, kernel 6.1, no root, locked bootloader). Wireless debugging active. **This is the main device and the only default ADB target.** Use `/root/adb_main.sh` (resolves the live transport); never hardcode its IP:port, because wireless debugging rotates it on every restart, and `adb -s R5CY63RDARF` does not resolve since the phone appears under its mDNS transport name. The AI PONT TV (`product:DVB99OB`, serial G99GLO0CHOD00138042, fixed 192.168.1.12:5555) is a **secondary lab device** — reach it with `/root/adb_tv.sh` (`$ADB_TV`), and never let it become the default. See "Device mix-up" below and wiki/android/AI-PONT-TV-DEVICE-PROFILE.md.
- **Device mix-up (mistake, 2026-10-05, now fixed):** the AI PONT TV profile overwrote `/root/device_profile.md` + `/root/DEV-LAB-NOTES.md`, and `$ADB` was set to `adb -s 192.168.1.12:5555` in both `/root/adb_env.sh` and `/root/.config/profile.d/adb.sh`. Since `android_ctl.sh` and `playbook_run.sh` read `${ADB:-adb}`, **the whole toolchain was driving the TV.** Fixes: `$ADB=/root/adb_main.sh` (SM-S721B), `$ADB_TV=/root/adb_tv.sh`; `.bashrc` ANDROID_SERIAL now resolves via `adb_main.sh --target` instead of the rot-prone `/root/adb_endpoint.txt`; `hc_ping.sh`, `shizuku_up.sh`, `screen_buffer.sh` pinned to `adb_main.sh`. **Generalised rule: never select a device by bare serial or by "any device present" — a second device on ADB makes both fail.** Match on a product string (`product:r12s` for the phone, `product:DVB99OB` for the TV), and check `/root/adb_main.sh --target` rather than bare `adb get-state`.
- **Kotlin/JVM toolchain verified working** (2026-10-03): kotlinc 2.4.20, Java 17.0.20, Gradle 9.8.0, Maven 3.10.0, local m2repo. See "Kotlin/JVM toolchain" section below.
- **Automation goal** (user directive 2026-10-03): Build a playbook-driven automation system — Termux proot → ADB shell + screen taps → deeplink/app control. Focus on shell, not screen. See "Automation APK / playbook" section below.

## FOCUS (user directive 2026-10-04, revised — was "SOLE FOCUS: MCP revenue")
- **THIS WEEK: community projects that could benefit from our knowledge base.** Plan, target list, sequencing and user/AI split: **`COMMUNITY-FOCUS.md`** in this repo. Lead with the MCP-audit defect classes (K1) and openSUSE internals (K2) — they are proven and cash-carryable.
- The MCP-audit revenue path is **PAUSED, not cancelled** for this week only; its state is frozen in `GO-TO-MARKET-MCP-AUDIT.md` (M1+M2 complete and published, M3 prepared with zero outreach, all remaining M3 items are user gates). Resumable.
- Top target is already 90% done: **3 open PRs on `chrisjohntapp/suse-mcp`** (#1 zypper.conf+RPM macro paths, #2 tool-dispatch signatures, #3 shutil.which). Verified live 2026-10-04 via API — all `open`, `mergeable: true`, 0 comments, `updated_at == created_at`, untouched since 2026-09-30. Unblocking them needs a **user ping** (outward contact is a user gate).
- Second target, no user gate until submission: **the unfilled OBS packaging gap** — a Tumbleweed-native `mcp-server-suse` package. Named as an unfilled gap in `wiki/OPENSUSE-MCP-LANDSCAPE.md` #2; OBS karma rewards it.
- **The real knowledge base is not `KNOLLAGE.md`** — that is a narrow auto-probe (host/Termux presence/Google auth/repo head). The transferable knowledge is enumerated as K1–K7 in `COMMUNITY-FOCUS.md` §1, each backed by work actually executed here.
- Gates that need the user (AI never does these): sending any ping or outward contact, openSUSE/OBS account submission, reversing the 2026-10-01 quiet-path decision by publishing anything user-facing.
- **HeyPuter/builder (user-nominated 2026-10-04)** — assessment in `wiki/HEYPUTER-BUILDER.md`. Apache-2.0, 217★, 2 weeks old, pushed 1 min before assessment. **`.github/` is HTTP 404 = zero CI**, while `npm test` chains 65 scripts and `prebuild: npm test` gates every build, and 3 open community PRs sit unverified. That missing CI is the one concrete, genuinely valuable gap we can fill (K4/K5). **Their MCP client is clean — read in full, no defect to claim, so do not lead with an MCP audit.** The `opencode` repo topic is positioning only; there are no agent adapter files in the tree. K2/K3/K6/K7 (SUSE, Android uid-2000, openSUSE membership) do not apply to it at all. Strategic prize: Puter distributes MCP servers, so it is a channel to the audit service's future customers. Blocker now cleared — see next line.
- **HeyPuter/builder local build (2026-10-04):** Node obtained WITHOUT zypper — `install nodejs24` was killed mid-RPM-transaction by signal 36 twice, so official aarch64 tarballs came from `cdn.npmmirror.com` instead: **/root/toolchain/nodejs (v24.18.1)** and **/root/toolchain/nodejs22 (v22.20.0)**, npm pointed at npmmirror. **There is no Ubuntu proot on this device** and `proot-distro` refuses to run nested (it errors rather than nesting). **Their suite is green: 68 tests, 0 real failures on BOTH Node 22 and 24** (65-66 pass, remainder killed by our signal 36). **`rc=164` = 128+36 = our freeze killing the process, NOT a test failure** — 5 tests first looked like failures and all passed on re-run; never believe a non-zero exit here without reading it. `npx vite build` = built in 3.74s; `npm ci` = rc=0, 114 packages, lockfile untouched. Their `npm test` chains 65 scripts with `&&`, so at ~1-in-15 per-launch kill the chance of a clean chain run is ~0.1% (observed 3/3 attempts rc=164) — **run tests individually**. **Deliverable ready: branch `ci/add-github-actions-workflow`, commit `617c3ea`, one file `.github/workflows/ci.yml`, NOTHING PUSHED.** Uses checkout@v7 + setup-node@v7 (my first draft used the stale v4 — majors 4-7 exist and v7 is a stable July 2026 release); matrix node 22/24 both verified locally, not guessed; `npx vite build` rather than `npm run build` because `prebuild` re-runs the whole suite. `npm ci` + build verified; the workflow itself is NOT executed since that needs GitHub runners.

## PRIOR FOCUS — MCP-audit revenue (PAUSED 2026-10-04, was sole focus from 2026-10-02)
- The agenda below was the only agenda item until done: **make money from MCP server audits** (user has no job; wants to test this path end to end).
- Plan, pricing, milestones, blockers, kill criteria: **GO-TO-MARKET-MCP-AUDIT.md** in this repo. Update its Progress log on every step; do not start side quests.
- Definition of done: first invoice **paid** (M5 target Nov 30), then a second repeatable sale. All other topics wait.
- Gates that need the user (AI never does these): legal-entity decision (CIPC business vs individual), Partner Center verification/agreements, pricing choice, outreach sending, invoicing.
- Marketplace facts verified 2026-10-02: South Africa PayPal payout = Yes ($50 threshold, monthly, ~1 day); listing free; 3% store fee only on Microsoft-processed transactions; professional services sellable via Private Offers; tax profile validates before payout profile.
- **Why the pause is not a loss of momentum:** M2's published assets are the same proof that makes T1–T2 credible, and M3 had no AI-doable work left.

## Devspace build log (2026-10-01)
- Android/Termux/ADB: paired+connected to SM-S721B over Wi-Fi; `adb devices` shows transport `100.76.192.70:45567`; Android 16, SDK 36, Samsung user/release-keys, verified boot green, One UI prop `80500`.
- `/root/devspace` created for findings: notes/findings/scripts/data/reports/tests/tmp/archive + STATUS.md.
- Knolage probe: `/root/devspace/scripts/knollage.sh` -> `/root/devspace/reports/KNOLLAGE.md`; `opencode.jsonc` now has a `knollage` reference.
- Python: `/root/devspace/py/venv` created; pytest/ruff/mypy/black/ipython installed; 2 tests passing, lint/typecheck clean.
- Android devtools: zypper installed `android-tools` 37.0.0-2.2 (+mkbootimg/partition); `adb`/`fastboot` in `/usr/bin`.
- Google: `/root/devspace/google` scaffolded; `gdrive_cli.py whoami` still unauthorised until OAuth refresh token is exported.
- Zypper: present 1.14.101; repos oss/non-oss/update/openh264/obs-zig enabled; dry-run showed only openSUSE-build-key + libcurl swap, not applied.
- Storage: no current read-only/hidden failure; `/data` 224G at 25% rw, `/storage/emulated` rw fuse, `/system`-family 100% is normal read-only Android images.

## Kotlin/JVM toolchain (verified 2026-10-03)
- **kotlinc 2.4.20** at `/data/data/com.termux/files/home/toolchain/kotlinc/bin/kotlinc` (downloaded from GitHub releases, sha256 verified)
- **Java 17.0.20** at `/data/data/com.termux/files/usr/lib/jvm/java-17-openjdk` (Termux JVM)
- **Gradle 9.8.0** at `/data/data/com.termux/files/home/toolchain/gradle-9.8.0/bin/`
- **Maven 3.10.0** at `/data/data/com.termux/files/home/toolchain/apache-maven-3.10.0/bin/`
- **Local Maven repo** at `/data/data/com.termux/files/home/m2repo` (seeded with kotlin-stdlib-2.4.20.jar + junit-jupiter)
- **Environment script**: `/root/tc_env.sh` — sources JAVA_HOME, PATH, MAVEN_OPTS, GRADLE_USER_HOME
- **ktdemo project** at `/root/ktdemo/` — FizzBuzz demo, Gradle build, compiled to `/root/ktdemo/classes/`
- **Verified working**: `java -cp "/root/ktdemo/classes:/tmp/ks.jar" dev.digivas.demo.DemoKt` produces correct FizzBuzz output
- **Note**: The freeze (SIGINT) kills long-running java processes. Use `setsid setsid nohup ... < /dev/null &` for any java command that might take >30s.

## Automation APK / playbook (user directive 2026-10-03)
- **Goal**: Playbook-driven automation — Termux proot → ADB shell + screen taps → deeplink/app control
- **Focus**: Shell commands first, screen taps secondary. Live screen view is nice-to-have.
- **What exists**: `/root/android_ctl.sh` (url, app, text, tap, swipe, notif, grant/revoke, get/put, shot, info, focus)
- **What needs building**: Playbook engine (YAML/JSON-defined sequences), Android APK trigger, live screen view
- **End goal**: Define a playbook like "open document → tap here → type there → save" and execute it via ADB

## Identity
- Terminal: aarch64 openSUSE Tumbleweed (proot on Android), /root container, /sdcard shared storage 225G
- AI: opencode 1.18.32, model muse-spark-1.3-contributor-free
- Cloud: Mega (primary bytes) + GitHub/GitLab (versioned memory mirrors); Nutstore/Jianguoyun parked

## ADB automation toolkit (verified 2026-10-03)
- `/root/android_ctl.sh` = drive the phone from adb shell (uid 2000, no root)
- Commands: `info`, `focus`, `shot [name]`, `url <url>`, `app <pkg>`, `text <string>`, `key <keycode>`, `tap <x> <y>`, `swipe <x1> <y1> <x2> <y2> [ms]`, `notif <title>|<body>`, `grant/revoke <pkg> <perm>`, `get/put/putf <ns> <key> <value>`, `shade/qs`, `home/back/stop <pkg>`
- Verified live: display 1080x2340@450dpi, screencap+pull works, `cmd notification post` works, `am start -a VIEW` opens URLs, `settings get global` works
- `put` refuses the `secure` namespace unless you use `putf`
- One-word command: "android ctl" -> AI runs `/root/android_ctl.sh <cmd>`

## Shizuku + rish (verified 2026-10-03)
- Shizuku 13.6.0 r1086 installed as `moe.shizuku.privileged.api`
- **Root cause of "server dies instantly"**: adbd reaps the entire process group when the adb shell session ends. Fix = hold the connection open: `adb shell "<libshizuku.so> & sleep 86400"`, detached with setsid+nohup
- `/root/shizuku_up.sh` does this: resolves starter path on device, verifies, retries 4x, starts+holds
- rish installed at `/sdcard/sui/rish` + `rish_shizuku.dex` (copied to Termux bin, RISH_APPLICATION_ID=com.termux)
- rish cannot run inside proot (exec of /system/bin/app_process returns EPERM) — must run from real Termux session
- One-word command: "shizuku up" -> AI runs `/root/shizuku_up.sh`

## Endpoint auto-reconnect (verified 2026-10-03)
- `/root/endpoint_sync.py` = HTTP receiver on port 8399. Contract: `POST /register/device` stores endpoint in `/root/adb_endpoint.txt`; `DELETE` clears; `GET` returns state
- `/root/autoconnect.sh` = watcher loop (60s). On new endpoint: `timeout 25 adb connect <ep>` then `/root/shizuku_up.sh`
- Verified end-to-end: POST endpoint -> connected -> shizuku_server up
- **2026-10-06 SECURITY FIX — `/tool/sh` was unauthenticated RCE, and the bind was `0.0.0.0`.** It validated with `c.startswith(SH_ALLOW)` where `SH_ALLOW` contained the string `"cat "`, then ran `subprocess.run(c, shell=True)`. A prefix test cannot see where one command ends and the metacharacters were never refused, so **any client that could reach :8399 could read `/root/.profile` — every credential in the lab — and run arbitrary commands**, via something as simple as `c=cat /root/.profile;id`. On a `0.0.0.0` bind that is the whole network the phone was on. Fixed: exact `argv[0]` allowlist (`SH_BIN_OK`, never a prefix), `shell=False`, explicit refusal of shell metacharacters, refusal of secret-bearing paths, and an optional shared-secret header (`ENDPOINT_TOKEN`, compared with `hmac.compare_digest`). **The bind default is now `127.0.0.1`** and a non-loopback bind *refuses to start* unless `ENDPOINT_TOKEN` is set — reachable has to be a deliberate choice. `ENDPOINT_BIND=0.0.0.0 ENDPOINT_TOKEN=… python3 /root/endpoint_sync.py` to expose it again. Verified after the fix: metachar and `.profile` requests both refused with a 4xx, `ls` still works.
- Historical note, now false: this used to say "Serving on 0.0.0.0:8399 inside proot". Loopback by default now.
- **2026-10-05 update:** `adb_endpoint.txt` is a *stale-prone* source — the phone's wireless-debugging port rotates on every restart (observed 38593 → 44207 → 38459 in one session), so this file alone is not a reliable target. `/root/adb_main.sh` prefers an already-connected `product:r12s` transport, then mDNS, then this file. Verified: after `adb disconnect` of the phone transport, `adb_main.sh` reconnected in 0.37s.
- Verified 2026-10-05: proot → phone over Tailscale **is** reachable: `http://100.76.192.70:8399/` returned HTTP 200 in ~10ms. (The older "did not answer" note was about a different host state; test the endpoint before trusting it.)

## Healthchecks watchdog (verified 2026-10-03)
- `/root/hc_ping.sh` = heartbeat reporting real state: mapper loop pid, endpoint receiver, autoconnect watcher, age of STORAGE_MAP.md
  - Its adb check is `/root/adb_main.sh --target` (**not** bare `adb get-state`): bare adb passes if ANY device is connected, so a live TV alone used to report a healthy lab while the main device was missing.
- `/root/hc_loop.sh` = runs every 300s (grace 600s)
- Check name: `proxy-lab`, grace 600s, no period = dead-man switch
- Credentials in `/root/.profile` as `HC_PING_URL` and `HC_API_KEY`
- One-word command: "hc ping" -> AI runs `/root/hc_ping.sh`

## Boot automation (verified 2026-10-03)
- `com.termux.boot` installed. Boot scripts in Termux home: `/data/data/com.termux/files/home/.termux/boot/`
- `00-wakelock` runs `termux-wake-lock` (counter to freeze)
- `10-devlab` background-starts `proot-distro login tumbleweed -- /root/boot_tasks.sh`
- `/root/boot_tasks.sh` waits up to 10min for adb transport, runs shizuku_up.sh, restarts map_storage_loop if stale
- After reboot: Wireless debugging is OFF by default, so adb wait times out and logs that it needs enabling by hand

## Network reachability (probed 2026-10-03)
- Egress is **selective AND variable** — same host can answer then stop
- **REACHABLE**: github.com + api.github.com + objects.githubusercontent.com, repo.maven.apache.org, maven.google.com, services.gradle.org, dl.google.com, api.adoptium.net, proxy.golang.org, crates.io, registry.npmmirror.com, files.pythonhosted.org, f-droid.org
- **BLOCKED**: repo1.maven.org (use repo.maven.apache.org), raw.githubusercontent.com, pypi.org, registry.npmjs.org (use npmmirror), healthchecks.io/hc-ping.com (variable)
- One-word command: "net probe" -> AI runs `/root/net_probe.sh`

## Android device facts — MAIN: SM-S721B (re-probed 2026-10-05)
- Model: SM-S721B (S24 FE), Android 16, SDK 36, build BP4A.251205.006, patch 2026-08-05, Samsung user/release-keys
- ro.serialno R5CY63RDARF, product `r12sxxx`/`r12s`, ABI arm64-v8a
- Fingerprint: `samsung/r12sxxx/r12s:16/BP4A.251205.006/S721BXXSEDZH9:user/release-keys`
- SoC: Exynos 2400 (s5e9945), kernel 6.1.157-android14-11, aarch64, Toybox
- WebView: com.google.android.webview (153.0.8010.36/801003603)
- No root: `su` absent, `adb root` refused, `ro.oem_unlock_supported` absent, verified boot green, SELinux Enforcing
- Greenify (`com.oasisfeng.greenify`) accessibility service ENABLED — kills background apps, will terminate Shizuku/MacroDroid/test apps mid-run
- Display: 1080x2340 @450dpi
- 2026-10-05 re-probe: 10 CPU cores, RAM 7,397,716 kB total (~7.1 GiB, ~2.2 GiB free at capture), `/data` 224G/73G used (33%), 653 packages / 174 user 3rd-party, uptime ~33.3h. Live profile `/root/device_profile.md`.
- Tailscale lives on the **phone**: `tun0` = 100.76.192.70/32, reachable from the proot (`:8399` → HTTP 200 in ~10ms). **CORRECTED 2026-10-25: the proot CAN run `tailscaled`.** The earlier claim ("no TUN device, so `tailscale up` must be done in Termux") was measured for **kernel-tun** mode and does not hold for userspace mode. Verified: `tailscaled --tun=userspace-networking --statedir=…` starts v1.104.1, creates and brings up a WireGuard device, enumerates the phone's real interfaces (`wlan0`, `rmnet17`, and Termux's own `tun1` at 100.76.192.70/32), and reports status **`Logged out`** — i.e. fully operational, one `tailscale up` from usable. No `/dev/tun` involvement at all. Kernel-tun mode still fails: the device nodes `/dev/tun` and `/dev/net/tun` are present but opening them is denied. So the phone↔lab link no longer *needs* Termux to start Tailscale; it is an optimisation, not a constraint.

## Android device facts — secondary lab device: AI PONT TV (probed 2026-10-05)
- Changhong AI PONT, Android 14 (SDK 34), product `DVB99OB`/`changi`, hardware m7332, serial G99GLO0CHOD00138042
- Fixed ADB address 192.168.1.12:5555 → `/root/adb_tv.sh` (`$ADB_TV`)
- 4x ARMv8 rev 4, **armv8l 32-bit userland** (arm64-only tooling will not run), ~1.8G RAM, `/data` 4.0G (69%), `/system` 655M + `/vendor` 222M both 100%
- 9 user 3rd-party apps (AnyDesk, Betapix Pluginstream TV, WebView Dev, aShellYou, TCL Browser, VLC, Google Videos, WADB, File Manager). 653-package figure above is the PHONE, not this TV.
- Display: 3840x2160 native, override 1920x1080, density 320
- Role: sideload / display / app-install testing. Lab device only.

## Data-call economics / metadata tier (2026-10-09, user concept)
- Benchmarked: `wiki/METADATA-TIER.md` + `/root/devspace/scripts/latency_bench.py`. Local read 0.37 ms vs adb `echo` 155 ms (419x), `getprop` 176 ms, `pm list packages -3` 219 ms, `dumpsys package` 6.1 s / 12 MB
- Rule: **read locally, never re-derive what is already parsed** — commit parsed JSON (`wiki/android/app_audit_20261009.json`, 148 KB, replaced a 12 MB dumpsys)
- `/` is f2fs `inline_data`/`inline_dentry`/lz4, so small files (MEMORY-CORE 4.4 KB) are stored in the inode — the fast tier already exists; no external drive needed
- External USB ntfs3 volumes are `ro` and Permission denied for uid 2000 → cannot be a tier

## App registry + app audit (2026-10-09)
- **Registry:** `wiki/android/APP-REGISTRY.md` — 33 in-scope apps with IDs LAB-A01..A33, versions read live from the device. Device folder `/sdcard/DevLab-Apps/` (id **DEVLIB-APPS-01**, `APKs/` + `scripts/`); the registry is the catalogue, the folder is the shelf. Rule: nothing is staged/installed without an ID + verdict
- **Audit:** `/root/devspace/scripts/audit_apps.py` parses one `dumpsys package` (→ `/tmp/opencode/pkgdump.txt`, 12 MB, never committed — the evidence gate blocks it) into `/tmp/opencode/app_audit.json`. 664 stanzas, 184 third-party
- **Removed:** `alsultan.shell` uninstalled on user instruction (LAB-X01) — it demanded the **Pro version** to open a second session and had shown `Unauthorized Access!` while `MANAGE_EXTERNAL_STORAGE` was denied
- **Removed 2026-10-09 (user-approved, all 10 verified uninstalled — third-party 185→175, total 664→654):** `alsultan.shell`, `com.panruyiapp.android.phone.system.update.check.samsung` (impersonates a Samsung system component), `yhaxhr.birgvn.bmwbne` (versionName literally `v3.4.0-spoofed`), `com.lenovo.anyshare.gps` (ShareIt clone with CONTACTS+LOCATION+CAMERA), `com.networkapps.casttv.screenmirroring`, `onevoucher.flash.com.a1voucher`, `com.dking.crocapp`, `com.flashbyte`, `com.monotype.android.font.CodersCrux`, `com.oasisfeng.greenify`
- **Function gaps opened (user-raised, now recorded in the registry):** local file transfer → covered by KDE Connect (LAB-A17) + Material Files; background hibernation → covered by IceBox + QuickFreeze; coding font → the `.ttf` survives in `/sdcard/Download/coders_crux.zip`; **live screen mirroring → NOT covered**, which is a real gap for `wiki/TV-LINK-FLOATING-CONTROLLER.md` (stills and recordings all work; live video never did)
- **Rule established:** evaluate the *function* before the risk. Deleting on evidence alone is how a lab quietly loses a capability
- **Accessibility services still ENABLED (3, worse than Greenify was):** `app.murinelauncher` (the current launcher), `com.asdoi.quicktiles`, `com.symeonchen.wakeupscreen`. A launcher holding an accessibility service can read screen content and act on it — that is a bigger surface than the app just removed. Not touched; flagged for decision
- **Two traps recorded:** root-manager presence (Magisk + APatch + KernelSU-Next) says nothing about which is *active*; Greenify's accessibility service is ON and kills background apps mid-run
- **Transports tested and DEAD** (all three, same day): `alsultan.shell` VIEW intent (Pro paywall), `com.termux/.RunCommandService` (`Requires permission com.termux.permission.RUN_COMMAND` — AM blocks before the app's code, so `allow-external-apps=true` cannot help), `termuxrunner` (holds the permission but exposes no "run this" intent — only widget/QS/event triggers)

## Android installed apps — KNOWN VARIABLE (revision 2, VERIFIED 2026-10-09)
- Full doc: `wiki/ANDROID-INSTALLED-APPS.md`; committed snapshot `wiki/android/INSTALLED-APPS-20261009/`; live copies `/root/devspace/tmp/installed_apps_*.txt`
- Refresh (one command, rc=0 tested): `/root/list_apps.sh --snapshot /root/dev-lab-memory/wiki/android`
- Counts 2026-10-09 14:16Z (revision 2b, live refresh): total **654**, system 479, third-party **175**, disabled 29. Earlier the same day: 664/479/185/30 — **10 packages uninstalled** (user-approved, all verified `Success`). Revision 1 (2026-10-03, dumpsys-based) said 246/162 and overcounts because dumpsys keeps stanzas for uninstalled apps that still hold data
- Device defaults (also VERIFIED 2026-10-09): HOME `com.microsoft.launcher/.Launcher`, IME `com.google.android.inputmethod.latin/...LatinIME`, browser for VIEW+http `com.microsoft.emmx/...IntentDispatcher`, dialer `com.samsung.android.dialer/.DialtactsActivity`. The launcher CHANGED since the Oct-3 inventory (was `com.katoaapps.openminilaunch`) — do not assume it
- Rules: any bare package count must carry its capture date; `pm` has no label API so package names are the only reliable identifier (labels need APK badging → blocked by the evidence gate); `--show-versionname` does not exist on Android 16 here, only `--show-versioncode`; disabled ≠ uninstalled; two root managers coexist (Magisk + APatch + KernelSU-Next) and presence in the list says nothing about which is active
- Scope caveat: user 0 only. A work profile / Secure Folder would be invisible — INCONCLUSIVE, flagged not resolved

## "Resources for Dev" folder inventory (2026-10-03)
- Path: `/sdcard/Download/Resources for Dev/`
- Contents: APatch_11224 APK, KernelSU_Next_v3.4.0 APKs (spoofed + regular), Loki_v1.apk, arm64_ChromePublic_HEVC APK, zimux-1.4.2.apk, foss-release.apk, Hybrid-Mount-6.2.2.zip, SAN_v2.2.6.zip, devicespooflab-v3.1.zip, KernelSUGrantToast.zip (x2), magisk_install_log
- **Verdict**: All root-exploration tools. Phone has no root, locked bootloader, no Magisk. These are dead ends on this device.

## Credentials (refs only, secrets in opencode.jsonc / .profile)
- NUTSTORE_USER=divivas.server@gmail.com, NUTSTORE_PASS in opencode.jsonc (401 — needs app password; parked anyway). NOTE 2026-10-24: this spelling differs from the account email `digivas.server@gmail.com` by one letter — if Nutstore is ever revived, check the username first, a wrong login also returns 401.
- GITLAB_TOKEN / GITHUB_USER / GITHUB_TOKEN / MEGA_EMAIL / MEGA_PASSWORD in /root/.profile
- Both sync scripts push via GIT_ASKPASS, so tokens never land in git config, remotes, or disk

## Storage map (auto every 30min)
- DB: /root/storage_map.db tables scans/disks/files/sessions/mega_files
- Mapper: /root/map_storage.sh + /root/map_storage_loop.sh (pidfile /tmp/map_storage_loop.pid, log /tmp/map_storage.log) + /root/master_map.sh
- AI dumps: /root/MASTER_MAP.md, /root/STORAGE_MAP.md, /root/sessions/LATEST.md, per-run /root/sessions/terminal_<scan>_<ts>.md
- Key files: /sdcard/Download/nautilus_nutstore_amd64.deb (64386), nautilus_nutstore_amd64-1.deb (63728), -2.deb
- .deb verdict: nautilus-nutstore-public 6.4.3 amd64 Debian GNOME extension — incompatible with aarch64 openSUSE. Correct core: nutstore_linux_dist_aarch64 6.4.3 in /root/.nutstore/dist (headless limits: no which/gi/Nautilus)

## Audit
- Nutstore MCP audit: /sdcard/Download/Nutstore-*-490Z.jsonl (JSONL, appended per call), copied to dev-lab-memory/audit.jsonl
- Backup: /root/backup/ + /sdcard/Download/terminal-backup-*.tar.gz + rebuild.sh
- Repo audit: dev-lab-memory/audit.jsonl (scans, savepoints, sync calls)

## GitLab plan (selected — DONE 2026-09-30)
- Use: Wiki pages (dev lab docs) + Repo memory (code+maps) + Work items (notes/tasks), toolsets=all (enables wikis opt-in)
- Repo: dev-lab-memory = MEMORY.md + MASTER_MAP.md + SPIDER_MAP.md + STORAGE_MAP.md + sessions/ + wiki/ + audit.jsonl
- Agent: opencode instructions load MEMORY.md + MASTER_MAP.md + DEV-PAPERS.md + STORAGE_MAP.md + LATEST.md; sync DB->repo->both mirrors each scan

## Rules for AI
- **NEVER BLUFF (user directive, 2026-10-01).** Report only what was actually executed or read. Never imply a script ran, a check passed, or data was verified without a real tool call in this session. Distinguish clearly between loaded-from-memory context and fresh verification. If something is unknown or not run, say so plainly. Guessing dressed as fact is the one failure mode the user will not tolerate.
- On load: read MEMORY.md, STORAGE_MAP.md, sessions/LATEST.md first
- On each task: append audit.jsonl entry; update MEMORY.md facts if changed; commit dev-lab-memory
- Never commit secrets (NUTSTORE_PASS, GITLAB_TOKEN) — keep in opencode.jsonc/env only

## Mega integration (2026-09-30)
- Account Digivas.server@gmail.com verified via mega.py (py3.10): 1.7G/25G used, 7492 entries
- SDK: mega.py (needs python<=3.10, asyncio.coroutine removed in 3.11+). Wrapper: /root/mega_cli.py [info|ls]
- Env: MEGA_EMAIL/MEGA_PASSWORD in /root/.profile (not in git)
- MCP options rejected: mega-claude-connector 0.1.9 broken (Server.list_tools removed); mega-mcp-server needs node+MEGAcmd; Anicodeth/mega-mcp public-links only

## Storage decision (2026-09-30)
- Nutstore PARKED (401, app password outstanding). MCP disabled (enabled:false), config kept.
- Primary: Mega (Digivas.server@gmail.com, 1.7G/25G) via /root/mega_cli.py

## Known benign warnings (2026-09-30, accepted)
- `background dependency install failed (NpmInstallFailedError)` in /root/.config/opencode: no node/npm/bun in container; no plugins configured so init continues normally. Install nodejs via zypper only if JS plugins needed.
- `failed to initialize fff` in /root: opencode file picker refuses fs-root/home dirs by design. Work in /root/dev-lab-memory for full picker features.

## Mega backup (2026-09-30)
- Folder /Tumbleweed-Dev-Lab (Km4VADbK) holds terminal-backup-20260930_203732.tar.gz (562023 bytes, qvZjwJjA)
- Upload path: root upload then move (mega.py dest-folder upload returns ENOENT, two-step works)

## Savepoint (2026-09-30)
- Script /root/savepoint.sh: on user request "save point" run it. Does: local scan + mega map + git commit + tarball to /sdcard/Download + audit entry + tag + push to both mirrors.
- Tag ordering invariant: the tag is created AFTER the audit commits and re-pointed at the final HEAD by `github_sync.sh/gitlab_sync.sh --tag-only NAME` (forced ref push). Verified: local tag == local HEAD == GitHub branch == GitLab branch == tag on both remotes.
- **Tag-drift trap (found 2026-10-04):** if the freeze SIGINTs `--tag-only` (it exits with *no output at all*, rc never observed because the wrapper dies), the remote tag stays one commit behind HEAD. `savepoint.sh`'s later plain `--tags` push then fails with `Updates were rejected because the tag already exists in the remote`, which **masks** the drift instead of reporting it. Verify with the APIs, not the push output: GitHub `GET /repos/<owner>/<repo>/tags?per_page=100` then match `name` -> `commit.sha`; GitLab `GET /api/v4/projects/<ns>%2F<repo>/repository/tags/<TAG>` -> `commit.id`. Both occasionally return an empty body for one attempt — retry before concluding anything. Repair: `--tag-only NAME` again (`+ bf0ee2f...86b62f8 ... (forced update)`). Check all six points: local HEAD, local tag, origin/master, gitlab/master, GitHub tag, GitLab tag.
- Both sync scripts are cwd-independent now (they cd into the repo themselves); previously the tag step only worked when the caller had already cd-ed there.
- First savepoint: 20260930_205504 (716K tarball, includes savepoint.sh itself).

## Memory integration (refreshed 2026-09-30 22:2xZ)
- /root/.config/opencode/opencode.jsonc is the wiring: `instructions` = 5 always-loaded files (dev-lab-memory/MEMORY.md, MASTER_MAP.md, DEV-PAPERS.md, live /root/STORAGE_MAP.md, live /root/sessions/LATEST.md); `references` = 8 on-demand docs (dev-papers, memory, master-map, credentials, github, gitlab, mega, post-tumbleweed).
- /root/memory_sync.sh ("memory sync") regenerates MASTER_MAP.md, verifies every instruction/reference path exists, checks the canonical file set, pushes both mirrors, appends an audit line. Run it after editing the config or adding a doc.
- Reload rule: instruction paths must point at files that exist; volatile state is loaded live (/root/STORAGE_MAP.md, /root/sessions/LATEST.md) while stable docs load from the repo copy.
- Backup of the pre-refresh config: /root/backup/opencode.jsonc.bak-*.
- GitLab MCP: remote server enabled with toolsets=all, Bearer {env:GITLAB_TOKEN} — authenticates on the next opencode restart.
- **hf-mcp-server (2026-10-10, VERIFIED WORKING):** `https://huggingface.co/mcp`, `type: remote`, `enabled: true`, `headers: {"Authorization": "Bearer {env:HF_TOKEN}"}` in opencode.jsonc. The user supplied a fineGrained token (displayName `Tpolg`, user **Digivas7**, id `6a5e9c4eb907a2bedc4bb0ca`, `canPay=false`, `isPro=false`), exported as `HF_TOKEN` in `/root/.profile`; the `?login` param was dropped in favour of the static-auth endpoint. Verified end to end with curl (session-id reuse, streamable HTTP): `initialize` → 200, `mcp-session-id` present, serverInfo `huggingface.co/mcp v0.4.28`; `notifications/initialized` → 202; `tools/list` → 200 with 4 tools (`hf_whoami`, `hub_repo_search`, `hub_repo_details`, `hf_fs`); three live `tools/call`s (`hf_whoami`, `hf_fs ls hf://models/trending`, `hub_repo_search`) → 200, no `isError`. Owner doc + probe: `wiki/HF-INFERENCE.md`, `/root/hf_probe.sh`. **The same session through opencode reported `anonymous`** because the token was appended to `.profile` after the server started (its env has `GITLAB_TOKEN`, not `HF_TOKEN`) — restart opencode to authenticate. **Inference Providers stay blocked: `/v1/chat/completions` → 402 "no remaining credits"** for a plain ping and for `tools`+`tool_choice=required`, so the function-calling guide is RECORDED, not runnable; `canPay=false` means buying credits needs a payment method first. Full history (2026-10-08 401 probe, headless-OAuth assessment) is in the git log of this line.

## SUSE MCP integration (2026-09-30 22:3xZ)
- Chosen: chrisjohntapp/suse-mcp (community, GPL-3.0-or-MIT, 1 star) = suse-ops-server, stdio MCP, 22 tools over zypper/OBS/openSUSE Wiki/system info. Not on PyPI, so run from the clone /root/mcp/suse-mcp with `uv run --quiet --python 3.14 --project /root/mcp/suse-mcp suse-ops-server`.
- Wired as mcp.suse-linux (local, enabled) in /root/.config/opencode/opencode.jsonc; PATH forced to include /usr/local/bin. Reference doc SUSE.md.
- Verified live: get_system_info, analyze_storage, check_database_freshness (15 DBs ~13h old, needs_sync false), run_system_health_check, fetch_news, manage_patterns (102 patterns).
- Root cause found and fixed: upstream hard-coded Fedora paths. Tumbleweed ships /etc/zypp/zypper.conf (not /etc/zypper/) and its RPM macros live in /usr/lib/rpm/macros + macros.d + platform/aarch64-linux (not a single /etc/rpm/macros file). Patched src/suse_ops_server/config.py accordingly; both tools now return real data (14 files, 355 macros, build_arch aarch64). Patch kept at /root/mcp/suse-mcp-tumbleweed.patch. Upstream suite: 230 pass, 1 pre-existing fail (test_analyze_storage_cache_stats).
- Fixes: installed `hostname` via zypper; wrote /usr/local/bin/uptime shim (procps 4.0.7 here ships no /bin/uptime) that reads /proc/uptime so reported uptime is real.
- Caution: install_obs_package / remove_packages / manage_orphans / optimize_mirrors are write tools — ask before use.
- PR https://github.com/chrisjohntapp/suse-mcp/pull/1 (open): SUSE path fix, merged macro sources, host-arch detection, 4 new tests.
- PR https://github.com/chrisjohntapp/suse-mcp/pull/2 (open): six unified tools were wired to wrong function signatures — query_file_ownership / optimize_mirrors / query_package_history raised TypeError on every call on any platform; manage_orphans / remove_packages / manage_install_reason bound args wrongly (force-cascade was unreachable). Fixed + 16 dispatcher tests. Suite 250 pass / 1 pre-existing fail.
- PR https://github.com/chrisjohntapp/suse-mcp/pull/3 (open): check_command_exists shelled out to the `which` binary, absent in this proot, so zypper-dependent tools all reported CommandNotFound. Replaced with shutil.which + 3 tests.
- Local checkout runs branch local/tumbleweed-fixes (merges all three PRs). Never leave /root/mcp/suse-mcp on main or the live server loses the fixes.
- Rejected: official SUSE Multi-Linux Manager MCP (needs podman + an MLM fleet server; N/A for one proot terminal).

## openSUSE registration (PARKED 2026-10-02 — not the focus; kept ready)
- Parked by the SOLE FOCUS directive above. Files stay ready; revisit only after the MCP-audit revenue path concludes.
- Single task: register on en.opensuse.org, confirm email, accept Guiding Principles, publish User:<openid> from /root/opensuse-profile.txt (38 lines, paste-ready).
- Why it is the first task: the Membership team has no tooling to verify contributions and asks for a linked evidence list. That list is the asset.
- Files: /root/TOMORROW.md (ordered checklist + what "done" looks like), /root/opensuse-profile.txt (wikitext only), /root/opensuse_setup.sh (prints both).
- Not done by the AI on purpose: no account registration, no acceptance of the Guiding Principles on the user's behalf.
- After that, when appetite allows: openSUSE:Junior_jobs (Build Service low-hanging fruit).

## Conversation record (READ THIS when the user refers to past work)
- The conversation record is `/root/.local/share/opencode/opencode.db` (SQLite, live while opencode runs; `-wal` is 4MB). Tables: session, message, part. Assistant token usage lives in `message.data.tokens`; peak single-call context has reached 309,890 and **compaction has never run** in any session.
- `SESSION_INDEX.md` (repo, auto) is the human-readable index of it: per session, span, token totals, peak context, and what the user actually asked for. Regenerate: `/root/session_index.py` (read-only, redacts secret shapes, excludes assistant reasoning).
- **If the user says we worked on something before and you cannot find it, read SESSION_INDEX.md before claiming it does not exist.** Twice on 2026-10-01 a whole morning session (07:48-14:08) was unread because nothing in this memory layer pointed at the DB. That is the failure this section exists to prevent.
- The user's 2026-10-01 standing complaint: fragments get answered with guesses instead of one question. Correct behaviour: when a term is not found, say what was searched and ask for ONE filename or ONE word, then grep the whole filesystem. Do not produce a menu of interpretations.

## Shizuku + rish (2026-10-03 — WORKS, root cause found)
- Goal: shell(uid) access on the phone from Termux without staying on wireless adb. Shizuku 13.6.0 r1086 (targetSdk 36) installed as `moe.shizuku.privileged.api`.
- **Root cause of "server dies instantly": adbd reaps the entire process group when the adb shell session that spawned it ends.** The starter always prints `info: shizuku_starter exit with 0` and looks healthy, yet the server is gone by the next command. Fix = hold the starting connection open: `adb shell "<libshizuku.so> & sleep 86400"`, detached with setsid+nohup.
- `/root/shizuku_up.sh` does this: resolves the starter path **on the device** (`/data/app` is invisible from the proot), verifies it with `test -f`, retries up to 4x, then starts + holds. Log `/tmp/shizuku_up.log`. `SHIZUKU_HOLD=NNN` overrides the hold time.
- **adb's shell stream is lossy in this proot**: characters drop intermittently (`moe.shizuku.pivileged`, `mU54JtS658oUaGh`). Never trust a single captured `adb shell` string — verify device-side and retry. `service check shizuku` says "not found" and `service list` omits it **even when the server is alive and working** — `service` is not a valid liveness test here; use `ps -A | grep shizuku_server` (needs a live shell session, the process is invisible to a one-shot `ps`) and a real rish call.
- rish install (fixed): `/sdcard/sui/rish` had `RISH_APPLICATION_ID="PKG"` unreplaced, and `chmod 400` on the dex is a **no-op on /sdcard** (fuse) so on Android 14+ the script aborts. Both files copied to `/data/data/com.termux/files/usr/bin/` (dex now `-rw-------`), `RISH_APPLICATION_ID=com.termux`. `~/.termux/termux.properties` has `allow-external-apps=true`.
- rish **cannot run inside the proot**: exec of `/system/bin/app_process` returns `Operation not permitted` (same reason `am` and `termux-reload-settings` fail). It must be run from a real Termux session. Verified working via `adb shell` from `/data/local/tmp/rish` + pushed dex (uid=2000(shell) returned).
- `sui-zygisk-v13.5.1-release` in /sdcard/Download is a **dead end on this phone**: it is a Magisk module (`libmain.so`/`libsui.so`, `post-fs-data.sh` calls `magisk -V`), and there is no Magisk and no `su` (`su: inaccessible or not found`, `adb root` = "cannot run as root in production builds"). Samsung + locked bootloader. Its `rish` is also a different implementation (`rikka.sui.shell.Shell`, needs a generated `rish.dex`).

## adb shell capability audit (2026-10-03 — the answer to "do I need root?")
- `/root/shell_caps.sh` = read-only audit of what uid 2000 can do on the connected phone. Run it before designing any PoC that seems to need root. Output = ground truth; doc = wiki/ADB-SHELL-CAPABILITIES.md.
- The reference file is `platform_frameworks_base/packages/Shell/AndroidManifest.xml` (the `com.android.shell` package): **551 uses-permission entries**. Notable ones: INSTALL_PACKAGES, DELETE_PACKAGES, GRANT_RUNTIME_PERMISSIONS, INSTALL_GRANT_RUNTIME_PERMISSIONS (`adb install -g` grants everything at install), WRITE_SECURE_SETTINGS, DUMP, SET_PREFERRED_APPLICATIONS, INJECT_EVENTS, MANAGE_EXTERNAL_STORAGE, LOCAL_MAC_ADDRESS. AOSP master is an upper bound; Samsung trims it.
- `/root/android_ctl.sh` = drive the phone from adb shell (no root): `info`, `focus`, `shot`, `url`, `app`, `text`, `key`, `tap`, `swipe`, `notif`, `grant/revoke`, `get/put/putf`, `shade/qs`, `home/back/stop`. Verified live 2026-10-03: display 1080x2340 @450dpi, screencap+pull works, `cmd notification post` works, `am start -a VIEW` opens URLs, `settings get global` works. `put` refuses the `secure` namespace unless you use `putf`.
- **screencap needs no root** — assumed otherwise by most people. It is a reliable visual assertion channel for any UI-driving PoC, and `cmd notification post` is an out-of-band channel from shell to human, which matters here because work dies silently.
- Tier model to design against: tier 1 = adb shell commands (free, now), tier 2 = Shizuku + rish (free, running), tier 3 = boot/kernel modification (wipe + Knox; **no published chain fits Android 16 / Exynos 2400 / kernel 6.1** — see wiki/TERMUX-ADB-SAMSUNG.md §4).
- Hidden APIs without root: `LSPosed/AndroidHiddenApiBypass` (2528★, Apache-2.0, pushed 2026-09-28, not archived) ships as a **Maven library** `org.lsposed.hiddenapibypass:hiddenapibypass` for your own app, not primarily a Magisk module. Device-wide alternative: `settings put global hidden_api_policy 1` (reads `null` on this device today). Non-SDK access is version-fragile — AOSP Android 16 has a "core platform api restriction".
- **Greenify** (`com.oasisfeng.greenify`) accessibility service is ENABLED on this phone and kills background apps. It will terminate Shizuku/MacroDroid/test apps mid-run and look like a PoC bug. Exclude targets in Greenify or disable it during E2E runs.
- Device facts re-verified 2026-10-03: 162 third-party packages, 438 binder services, 1363 props, `su` absent, `adb root` refused, `ro.oem_unlock_supported` absent (OEM Unlock toggle off), kernel 6.1, s5e9945 (Exynos 2400), verity enforcing.
- Kernel-exploit landscape 2026 (live API check): LSPosed/LSPromise 433★ (CVE-2026-49881 Telecom 0-day + CVE-2026-43284 DirtyFrag, **needs Android 17**, tested Pixel 10, no license), ghostlock-oneplus 383★ (CVE-2026-43499, OnePlus), IonStack-S22U 82★ (same CVE, S22U), CVE-2025-21479 (Qualcomm Adreno — impossible on Exynos).

## adb endpoint auto-reconnect via webhook (2026-10-03)
- Solves the session's worst recurring failure: after a reboot or a toggle, `adb mdns services` is empty and nobody knows the phone's wireless-debugging port. The phone has an app that can POST the active endpoint on wireless-debugging enable - that is now wired into the lab.
- `/root/endpoint_sync.py` = tiny stdlib HTTP receiver, port **8399** (8399, not 8322 - that port is taken by another local app). Contract: `POST /register/device` (plain `IP:port` or JSON with `endpoint`/`ip`/`address`/`host`) stores it in `/root/adb_endpoint.txt`; `DELETE` clears it; `GET` returns current state. Log `/root/endpoint_sync.log`.
- `/root/autoconnect.sh` = watcher loop (60s). On a new endpoint it runs `timeout 25 adb connect <ep>` then `/root/shizuku_up.sh`, so adb + Shizuku come up unattended. Log `/root/autoconnect.log`. **The `timeout` on adb connect is essential** - a dead endpoint blocks forever otherwise (observed).
- Verified end to end 2026-10-03: POST 192.168.1.15:42425 -> connected -> shizuku_server up (pid 8654) -> "shizuku up" logged.
- Serving on 0.0.0.0:8399 inside the proot is reachable at 127.0.0.1:8399 from the proot. NOT verified: reaching it from the phone's app over the Tailscale IP (100.76.192.70:8399 did not answer from inside the proot). If the sending app blocks cleartext HTTP, it will need an HTTPS URL.
- Both processes keep getting SIGINT'd by the freeze even when started with setsid+nohup (bg.sh included). `setsid setsid nohup ... < /dev/null &` survived longest. Verify with pgrep after starting anything long-lived.

## External liveness watchdog (healthchecks.io, 2026-10-03)
- healthchecks.io IS reachable from the proot (verified: site 200, hc-ping.com 200). f-droid.org and registry.npmjs.org are not, so egress is selective, not absent.
- Check `proxy-lab`, grace 600s, no period = dead-man switch. Its real UUID was fetched with the Management API; the strings first pasted into chat were **not** UUIDs and returned `400 invalid url format`. Never guess a ping URL from the UI text - look up `ping_url` via `GET /api/v3/checks/` with the `X-Api-Key` header.
- `/root/hc_ping.sh` = heartbeat that reports **real state**, not mere liveness: mapper loop pid, endpoint receiver, autoconnect watcher, `adb get-state`, and age of STORAGE_MAP.md. All pass -> ping success; any fail -> immediate `/fail` ping instead of waiting for the grace window. Log `/root/hc_ping.log`.
- `/root/hc_loop.sh` = runs it every 300s (grace is 600s). Both started with `setsid setsid nohup ... < /dev/null &` because the freeze SIGINTs anything else.
- Credentials in `/root/.profile` as `HC_PING_URL` and `HC_API_KEY` - never in git, never in audit.jsonl. One-word command below.
- **Already paid for itself**: the first run reported `mapper=DOWN` - the 30 min mapper loop had been killed by the freeze again since 11:21. That is the third time this session. Silent death is the dominant failure mode here, so it gets an external check now.

## Network reachability map (probed 2026-10-03, /root/net_probe.sh)
- Egress is **selective AND variable** - the same host can answer then stop. Never conclude "blocked" from one failure; re-probe.
- **REACHABLE:** github.com + api.github.com + objects.githubusercontent.com (releases work), `repo.maven.apache.org`, maven.google.com, services.gradle.org, dl.google.com (Android SDK), api.adoptium.net, proxy.golang.org, crates.io, `registry.npmmirror.com`, files.pythonhosted.org, f-droid.org.
- **BLOCKED:** repo1.maven.org (use repo.maven.apache.org instead), raw.githubusercontent.com, pypi.org, registry.npmjs.org (use npmmirror), mirror.sunred.org from the proot (it works from Termux - the two are not equivalent), and healthchecks.io/hc-ping.com which answered 200 at 12:45 and were blocked at 14:46.
- Consequences: Kotlin/Android builds are viable here (Gradle + Maven Central via the apache.org hostname + Google Maven + SDK repo). npm must be pointed at npmmirror. The watchdog can false-alarm if hc-ping is unreachable - treat a missing ping as "network", not "lab down".
- `download.opensuse.org/.../repomd.xml` returns 404 not a timeout = host reachable, wrong path. The zypper failure was a corrupt transfer of one package (file-magic), not connectivity.

## Android APK builds without Gradle (2026-10-04, pending 3 packages)
- RE toolchain **installed 2026-10-08, re-verified live 2026-10-09**: `/root/fetch_re_tools.sh --verify` rc=0 → **jadx 1.5.6** + **apktool 3.0.3** (plain JVM jars in `/root/tools/`, wrappers `/root/bin/jadx` `/root/bin/apktool`, sha256 pinned at install). `re_apk.sh` step 7 is now dex→java, so offline triage is end-to-end. Still absent: **ghidra, frida** (frida is device-side). Owner doc `wiki/ANDROID-RE-REFERENCES.md`
- **REINIT guide: wiki/REINIT.md** - rebuild this lab from a wiped phone or recreated proot, including the 10 invariants that cost the most time to learn. Read it first in a new session.
- Gradle is unnecessary here: Termux ships **native aarch64** `aapt2` (16.0.0.4), `aapt`, `d8` (37.0.0), `apksigner` (37.0.0). `pkg` refuses to run as root from the proot, so **the user** must run `pkg install aapt2 d8 apksigner openjdk-21`.
- `/root/build_apk.sh <project>` = kotlinc -jvm-target 17 -> d8 --min-api 26 -> aapt2 link -I android.jar -> inject dex -> apksigner, each stage failing loudly (notably: verifies classes.dex exists, and verifies the signature after signing). Generates its own debug keystore.
- `android.jar` (27.8 MB) came from `platform-36-ext19_r01.zip` (66 MB, dl.google.com) into `…/toolchain/android-platforms/`. The directory inside the zip is `android-36-ext19/`, NOT `android-36/` - a wrong extract pattern silently produced nothing.
- App source `/root/apksrc/`: a home launcher whose only job is showing live lab state (hc_ping heartbeat, adb endpoint, watcher count, storage, memory) as cards, refreshed every 5s, tap opens Termux at the matching path, long-press opens Settings. Manifest declares LAUNCHER + HOME. Honest limit: as its own uid it cannot read /root, so each probe runs as a subprocess with a 4s bound and only output crosses the boundary; Termux must be installed.

## One-word commands
- "shizuku up" -> AI runs /root/shizuku_up.sh (start Shizuku over wireless adb and hold the session so the server survives).
## Boot automation via Termux:Boot (2026-10-03)
- `com.termux.boot` is installed. Boot scripts live in the **Termux** home, not the proot: `/data/data/com.termux/files/home/.termux/boot/` (they run under `/data/data/com.termux/files/usr/bin/sh`, so the proot must be re-entered explicitly).
- `00-wakelock` runs `termux-wake-lock` — this is the direct counter to the freeze that has been SIGINTing long jobs.
- `10-devlab` background-starts `proot-distro login tumbleweed -- /root/boot_tasks.sh` (nesting proot inside proot is avoided by letting Termux do the login).
- `/root/boot_tasks.sh` (inside the proot) waits up to 10 min for an adb transport, runs `/root/shizuku_up.sh`, and restarts `/root/map_storage_loop.sh` if its pidfile is stale. Log `/root/boot.log`.
- Caveat: after a reboot **Wireless debugging is off by default**, so the adb wait will time out and log that it needs enabling by hand. The script says so rather than failing silently.
- Discovered while testing: `/tmp/map_storage_loop.pid` had a stale pid (18860) with no process - the 30 min mapper loop had died at some point during the freezes. Restarted (pid 16249) and verified alive with mega mapped 7494 entries, scan_id 112.
- "build apk" -> AI runs /root/build_apk.sh <project> (kotlinc + d8 + aapt2 + apksigner, no Gradle; needs Termux aapt2/d8/apksigner).
- "net probe" -> AI runs /root/net_probe.sh (reachable vs blocked destinations; re-probe before trusting any of it).
- "hc ping" -> AI runs /root/hc_ping.sh (lab health heartbeat to healthchecks.io: mapper/receiver/autoconnect/adb/scan age).
- "android ctl" -> AI runs /root/android_ctl.sh <cmd> (info/focus/shot/url/app/text/key/tap/swipe/notif/grant/revoke/get/put/shade/home/back/stop). Drive the phone from adb shell, no root.
- "shell caps" -> AI runs /root/shell_caps.sh (read-only audit of uid 2000 capability on the connected phone: baseline + AOSP 551 permission surface + live probes). Run this before assuming a PoC needs root.
- "Dev-Lab-init" -> AI runs /root/devlab_init.sh (memory check, loop ensure, fresh scan+mega map, env checks).
- "save point" -> AI runs /root/savepoint.sh (scan, commit, tag, tarball, github + gitlab sync, audit).
- "master map" -> AI runs /root/master_map.sh (regenerate MASTER_MAP.md).
- "memory sync" -> AI runs /root/memory_sync.sh (verify/repair the whole memory layer, push both mirrors).
- "suse check" -> AI runs /root/suse_mcp_check.sh (probe the SUSE MCP server the way opencode does: 11 read-only calls, prints healthy/degraded).
- "opensuse setup" -> AI runs /root/opensuse_setup.sh (prints the openSUSE registration steps + the paste-ready file path). Checklist in /root/TOMORROW.md, wikitext in /root/opensuse-profile.txt.
- "leak scan" -> AI runs /root/leak_scan.sh (read-only hunt for every credential value across git objects, DBs, logs, sessions and tarballs; prints PUBLISHED/LOCAL/CLEAN).
- "scrub history" -> AI runs /root/scrub_history.sh (value-first history rewrite incl. tags, gc, force-push both mirrors; handles the GitLab protected-branch dance). See LEAKS.md.
- "session index" -> AI runs /root/session_index.py (regenerate SESSION_INDEX.md from opencode.db, read-only). Use before claiming past work does not exist.

## GitHub integration (2026-09-30) — superseded by "GitHub live" below, kept as the build log
- gh 2.102.0 at /root/bin/gh (official linux_arm64 static build). Sync script /root/github_sync.sh [--check|--init|--push|--tag NAME], docs GITHUB.md.
- Push uses GIT_ASKPASS so GITHUB_USER/GITHUB_TOKEN stay in /root/.profile only.
- Secret guard: scans before every commit (glpat-…, ghp_…, github_pat_…, the Mega password literal, literal *_TOKEN=/*_PASS=) and aborts.
- Leak found+scrubbed: live GitLab PAT was committed in sessions/terminal_8..13. History rewritten (filter-branch + reflog expire + gc). It also survived one re-commit because map_storage.sh copied /root/sessions/ back in — fixed by scrubbing the source files and adding redact_secrets() to the mapper. Rotation deprioritised (disposable-key policy).
- savepoint.sh, devlab_init.sh and map_storage_loop.sh all had MEGA_PASSWORD hardcoded; all now source /root/.profile. /root/bin/python3 shim (uv 3.10) added for the Nutstore client.

## Nutstore Linux verdict (2026-09-30)
- Downloads page "arm64" option serves nutstore_linux_dist_aarch64.tar.gz (200); nutstore_linux_dist_arm64.tar.gz is 403 (no such file).
- install_core.sh ran ok -> ~/.local/share/applications/nutstore-menu.desktop. Python side starts, but bundled JRE/SWT dies (no DISPLAY, no Xvfb) => GUI client unusable headless. Nutstore stays parked.

## GitHub live (2026-09-30 21:54Z)
- Private repo created: https://github.com/digivasserver-ai/dev-lab-memory (visibility PRIVATE, verified via gh api)
- Token in use: classic PAT ghp_… supplied by user, stored /root/.profile (0600) only; push path = GIT_ASKPASS, never in git config/remote.
- Local branch `master` tracks origin/master. `savepoint-<ts>` and snapshot tags mirrored.
- Token also lives in opencode session logs (/root/.local/share/opencode/*) because it was pasted in chat. Accepted: keys are disposable (see credential policy).
- map_storage.sh now redacts tokens/passwords from every generated snapshot before git (belt-and-braces after the leak).
- Old /sdcard + Mega tarballs still contain the retired GitLab token; left alone deliberately (disposable keys, 4.7G duplicates not worth the churn).

## GitLab integration complete (2026-09-30 22:0xZ)
- glab 1.120.0 (official linux_arm64 tarball, sha256 verified) at /root/bin/glab.
- /root/gitlab_sync.sh [--check|--init|--push|--tag NAME] — same contract as github_sync.sh; remote name `gitlab`; push user `oauth2` via GIT_ASKPASS.
- Private project https://gitlab.com/digivas.server/dev-lab-memory created via POST /api/v4/projects; master pushed with tags; api 200 verified. Namespace/user digivas.server (id 38708282).
- Auto-push wired into map_storage_loop.sh (after each scan, next to GitHub) and into savepoint.sh with the savepoint-<ts> tag.
- Docs: dev-lab-memory/GITLAB.md; master map + spider map updated (GitLab no longer "parked").
- Env knobs: GITLAB_HOST, GITLAB_NAMESPACE, GITLAB_REPO.

## Leak forensics (2026-09-30 23:5xZ)
- /root/leak_scan.sh fingerprints the credential values from /root/.profile (sha256 prefix, value never printed) and hunts them across git objects+reflog+tree, storage_map.db, opencode.db(+wal), opencode.log, prompt-history.jsonl, sessions/*.md and every /sdcard tarball (decompressed). Second pass hunts unknown shapes.
- /root/scrub_history.sh rewrites history value-first (nothing hardcoded), with --tag-name-filter cat so old commits are not reachable via savepoint tags, then force-pushes branch+tags to both mirrors.
- It found a leak my earlier checks missed: MEGA_PASSWORD was in commit a3209c9, reachable from origin/master, gitlab/master and 3 tags — earlier verification only grepped GitLab/GitHub token shapes. Now: 0 occurrences of any live secret in any git object; mirrors at 134d9ec.
- Traps documented in LEAKS.md: GitLab master protection blocks force push (PUT allow_force_push is a no-op; DELETE+recreate); find/xargs missing in this proot made a tree-filter silently no-op; filter-branch evals the tree-filter so an unquoted s|..|..| becomes a shell pipe.
- New leak channel found: /root/backup/prompt-history.jsonl.bak (a backup of an already-scrubbed file) was re-including the GitHub PAT into every new savepoint tarball. Backup now scrubbed too.

## Quiet-path decision (2026-10-01, user delegated)
- User chose to stay quiet: no outbound marketing, no sending the landscape doc, no PR follow-up spam.
- The openSUSE landscape inventory was removed from the public toolkit (README + git history, old URL now 404) and parked privately at wiki/OPENSUSE-MCP-LANDSCAPE.md. It was never sent to anyone.
- Public repo keeps only the tooling + methodology. Honest caveat: GitHub may retain the old commit object for a while even after a force-push; the content was benign, and the amended commit is what the repo shows.
- openSUSE User: profile page drafted privately at wiki/OPENCONTRIBUTIONS.md, in the exact evidence format the Membership team requires (they have no tooling to verify contributions). Publishing needs the user's own account and agreement to the Guiding Principles — the AI does not register accounts on their behalf.
- Position on openSUSE karma, recorded: karma pays $0 structurally; conversion to money happens only via a hiring/vouching conversation; quiet + a linked evidence list is the mechanism, publicity is not.

## Public portfolio (2026-10-01)
- github.com/digivasserver-ai/mcp-audit-toolkit (public, MIT): leak_scan.sh (parameterised: --target/--profile/--env/--no-shape), suse_mcp_check.sh, docs/METHODOLOGY.md (three MCP defect classes), docs/OPENSUSE-MCP-LANDSCAPE.md (independent inventory of SUSE-ecosystem MCP, no endorsement claim, written so openSUSE can use it for positioning).
- Profile README in the special repo digivasserver-ai/digivasserver-ai; name/bio updated.
- Publish gate: leak_scan on the public tree before every push (no credential values, no secret shapes outside the scanner's own regexes).
- Upstream: 3 open PRs on chrisjohntapp/suse-mcp (#1 SUSE paths + macro merge, #2 dispatcher mapping, #3 shutil.which).

## Credential policy (decided by user 2026-09-30)
- Keys and accounts are FREE AND DISPOSABLE. Rotation is explicitly deprioritised; do not keep pushing it.
- Verified: chmod 600 is NOT enforced in this proot (user nobody read a 600 root file). File modes are cosmetic; only real fix is not writing secrets to disk / swapping them.
- CREDENTIALS.md = swap runbook: one file (/root/.profile) holds all env credentials; nothing hardcoded in scripts; no creds cached in git config, remotes, ~/.config/gh, ~/.config/glab-cli.
- Guards kept because they are free: mapper redacts secrets from snapshots; both sync scripts abort on a secret before committing.
- prompt-history.jsonl scrubbed (backup /root/backup/prompt-history.jsonl.bak). opencode.db/-wal/opencode.log still hold pasted keys — deliberately not touched while opencode runs (live SQLite + log fd); acceptable for disposable keys.

## UniHub — unified messaging hub (user directive 2026-10-04, built same day)
- **What**: one inbox for WhatsApp / Discord / Slack / Element, every row badged `[WA] [DC] [SL] [MX]`, tap to thread, reply inline. Package `dev.digivas.unihub` v1.0, installed + listener enabled, MainActivity verified on top.
- **Connector**: `HubListener` (NotificationListenerService) captures MessagingStyle history + big text, caches RemoteInput reply actions per live notification; `HubStore` (plain SQLite) holds threads; `MainActivity` is the badge inbox (programmatic UI, zero resources).
- **Build** (`/root/unihub/build.sh`, fully offline — no Gradle, no downloads): kotlinc → d8 (kotlin-metadata warnings non-fatal) → `apkbuild.py` (pure-Python binary-manifest writer + zipalign, replaces x86_64-only aapt2/zipalign) → jarsigner v1 → apksigner v2 (targetSdk 35 requires v2; flag form is space-separated `--ks-pass pass:...`).
- **Hard lessons**: aapt2/zipalign are x86_64 ELFs (e_machine 62, dead on aarch64); binary manifests REQUIRE the 0x0180 ResourceMap (attr IDs read empirically from on-disk APK pool-heads — Pool class in apkbuild.py); `cmd notification allow_listener` needs the FULL class name (short `.HubListener` silently no-ops); Python zip must use raw deflate (`compressobj(-15)`), not `zlib.compress`.
- **Not yet live-tested**: capture of a real incoming message (needs someone to message you, then open UniHub). Next: platform icon assets (badges are text codes v1), conversation shortcuts, Matrix/Discord/Slack API send paths.
- **Keystore**: `/root/unihub/unihub-debug.keystore` (NOT in git).

## Automation stack (built 2026-10-03, user directive: zypper+python+adb+java/kotlin via proot)
- Stack: proot hosts everything. Phone = serpent, proot = speaker. No root needed anywhere.
- Playbook executor `/root/playbook_run.sh` (list/validate/run/--dry-run) -> `/root/android_ctl.sh`
  (shell commands incl. new `start`/`burst`). Reader on fd 3, adb stdin sealed (stdin-eating bug fixed twice).
- Playbooks `/root/playbooks/`: device-info, open-url, test-notification, take-screenshot, open-gmail, open-ashell (muscle memory: resolve component once, force-stop first, `am start -n`), icebox-burst.
- Lessons: `monkey` launch fails silently (use resolve-activity + am start -n); burst = single adb session (start+captures together, pulls after); expect SIGINT, retry once, verify not exit codes.
- HTML side-menu GUI `/root/shell-gui.html` served at `http://127.0.0.1:8399/gui` by `endpoint_sync.py`
  (routes /gui + /tool/<name> whitelisted + /tool/type?s= + ARG_TOOLS ?arg= sanitised). Rem units + light/dark follow phone settings.
- Parseltongue (named 2026-10-03): the toolcall parsing layer (parse_qs + whitelist + GUI prompt buttons).
- Screen buffer `/root/screen_buffer.sh`: constant timestamped device captures (~1fps), 5GB cap oldest-first delete, pull on demand. Screen record `/root/screen_record.sh`.
- APK housing model: each APK owns tool calls by function; playbook = routing reference (wiki/AUTOMATION-PLAYBOOK.md).
- Brail dictionary `wiki/APK-DICTIONARY.md`: 20 on-disk APKs parsed via pure-python AXML (`/root/axml.py`).
  MinkLauncher files = OpenMiniLaunch v2.0.0 (default HOME). Zimux installed (com.zimux TerminalActivity, session tabs + key bar).
- Package inventory `wiki/PACKAGE-INVENTORY.md`: 246 third-party stanzas from pasted dumpsys (live 162).
- KernelSU modules in Download/Resources for Dev mapped (GrantToast/Hybrid-Mount/AppNuker/DeviceSpoofLab/sui).
- Full dev notes: /root/devspace/notes/shell-gui.md (speed rules). Kotlin 2.4.20 verified (jansi stderr noise is non-fatal).
