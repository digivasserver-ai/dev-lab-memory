# Exposure drafts — 2026-11-10

Drafts only. Nothing posted. Each is sized for its venue, and every number is traceable
to `wiki/SIGNAL-36.md`. Where the finding is uncertain, the post says so — that is what
makes it credible in these communities, and it is what makes it survive scrutiny.

**Before posting any of these, replace the link to the write-up with the final URL and
paste the full post into the editor yourself.** Do not paste from a file containing
anything you would not want public.

---

## A. r/termux

**Title:** Android kills ~10–15% of your short-lived processes with signal 36 — here's the measurement and the one-line fix

**Body:**

If you've ever had `git` die with `Real-time signal 2` (exit 164), `python3 -c` fail
sporadically, or a file end up truncated after a redirect, this is probably why.

Android's platform profiler (`traced_perf`) sends kernel signal 36
(`BIONIC_SIGNAL_PROFILER`, `__SIGRTMIN+4`) to sample a process's stacks. The default
disposition of a real-time signal is *terminate*, so any process without a handler dies
on receipt.

I measured it on an S24 FE (Android 16, aarch64 openSUSE Tumbleweed proot, all inside
Termux). Kill rate by process lifetime:

| lifetime | killed | rate |
|---|---|---|
| `/bin/true`, `bash -c "exit 0"` | 0/30 | 0% |
| `sleep 0.001`, `sleep 0.01` | 0/40 | 0% |
| `sleep 0.05` | 1/40 | 2% |
| `sleep 0.2` | 6/40 | 15% |
| `sleep 1.0` | 2/25 | 8% |
| `sleep 3.0` | 3/25 | 12% |

**Under ~20 ms you're effectively immune. Between ~20 ms and ~200 ms risk climbs, then
plateaus at ~10–15%. Making processes longer buys nothing.**

The fix, at N=100:

| command | default | `trap '' 36` inline | guard via `.profile` only |
|---|---|---|---|
| `sleep 0.2` | 13/100 (13%) | **0/100** | 3/100 (3%) |
| `git rev-list --count HEAD` | 10/100 (10%) | **0/100** | — |
| `python3 -c print` | 3/100 (3%) | **0/100** | — |

`trap '' 36` sets `SIG_IGN`, which is inherited across fork+exec and cannot be reset by
children. **Inline guard: 0/300.**

The `.profile` route only gets you partway. A shell has to *start* before it sources
`.profile`, and in that window signal 36 still terminates — so the guard-setting process
itself is exposed. Put `trap '' 36` at the top of the script that matters.

Two things I could not prove, stated plainly:
- I identified the sender from AOSP's `reserved_signals.h`, the device's own
  `traced_perf.rc` comment, and the daemon running with `CAP_KILL` — **not** from an
  strace of the kill itself.
- `persist.traced_perf.enable` and `traced.lazy.traced_perf` both read empty on my device
  while the daemon runs, which AOSP's own logic says shouldn't happen.

Also: `setsid` and `nohup` do **not** help. I re-measured at N=100.

Full write-up with reproduction commands: https://digivasserver-ai.github.io/signal-36.html
Generalised primitives (atomic writes, parent-shell retries, git lock recovery):
https://github.com/digivasserver-ai/durable-sh (MIT, 18/18 tests)

If anyone with a rooted device or a different OEM wants to run `stop traced_perf` and
confirm the kills stop, I'd genuinely like the data — that's the one experiment I can't
do from an unrooted shell.

---

## B. r/openSUSE

**Title:** Building Android apps on aarch64 openSUSE Tumbleweed (Termux/proot): the aapt2 override that makes it work

**Body:**

Short version for anyone trying to build an Android APK on ARM64 Linux: **`aapt2` is the
only native binary in the critical path.** `d8`, `r8`, `zipalign` and `apksigner` are JVM
tools and run fine on aarch64.

The fix is a Gradle property pointing at a native ARM build of `aapt2`:

```properties
android.aapt2FromMavenOverride=/data/data/com.termux/files/usr/bin/aapt2
```

Symptoms before the fix: `AAPT2 aapt2-9.1.1-…-linux Daemon #0: Daemon startup failed`,
repeatedly, across `processDebugResources` and library AAR transforms. It looks like a
resource bug. It is an x86-64 ELF being executed on aarch64.

Three more traps, each of which cost me an afternoon:

1. **`compileSdk 37` is invisible to `sdkmanager`.** `Failed to find package` — but the
   platform exists. Google moved to a v4 repository XML that older cmdline-tools can't
   parse, and it's named `platform-37.2_r01.zip` now. Download it directly; the zip nests
   an `android-37.2/` directory that you have to flatten. Do *not* lower `compileSdk` to
   "fix" it — newer AndroidX artifacts check AAR metadata and you get 14 errors instead
   of one.
2. **Toolchain spec ≠ `JAVA_HOME`.** Pointing `JAVA_HOME` at JDK 21 does not satisfy
   `languageVersion = 17`. You need
   `org.gradle.java.installations.paths=/data/data/com.termux/files/usr/lib/jvm/java-17-openjdk`.
3. **The configuration cache replays stale failures.** After changing JDK or toolchain,
   the identical error comes back from cache. `rm -rf .gradle/configuration-cache` and
   build with `--no-daemon --no-configuration-cache`.

Also: `trap '' 36` at the top of the build wrapper. Android's `traced_perf` sends signal
36 to short-lived processes, so Gradle's helper processes intermittently exit 164
mid-build.

Write-up with the exact commands: https://digivasserver-ai.github.io/arm64.html

Not a packaging recipe, just the specific pieces that took longest to find. If anyone
maintains an Android SDK package for openSUSE, I'd be interested in the state of that.

---

## C. X / social (short form)

Two posts, a few days apart.

**Post 1:**

> Android silently kills ~10–15% of your short-lived shell processes with signal 36
> (`traced_perf` → `BIONIC_SIGNAL_PROFILER`, default = terminate).
>
> `git` exits 164. `python3 -c` fails randomly. Files truncate mid-write.
>
> Measured at N=100, with the one-line fix: https://digivasserver-ai.github.io/signal-36.html
>
> (no, `setsid`/`nohup` don't help — I checked)

**Post 2:**

> Second thing I learned building on ARM64 Android: `aapt2` is the *only* native x86-64
> tool in the Android build chain. Everything else is JVM.
>
> One Gradle property fixes it:
> `android.aapt2FromMavenOverride=/path/to/arm64/aapt2`
>
> Write-up: https://digivasserver-ai.github.io/arm64.html

---

## D. Hacker News / Lobsters (only if A did well elsewhere)

**Title:** Android's platform profiler kills your short-lived processes with signal 36

Use A's body, trimmed: keep the two tables, the one-line fix, and the honest-limits
paragraph. Drop the repo plugs to one line. HN rewards the measurement and the "what I
couldn't prove" section; it punishes anything that reads as promotion.

---

## E. Rules for every post

- **Answer comments.** The first 3 hours decide reach. "I don't know, here's what I'd
  measure" is a good answer.
- **Never claim civil-infrastructure use or enterprise replacement.**
- **Do not link the private memory repo.** Only the public site and `durable-sh`.
- **One venue at a time.** If r/termux takes off, wait before r/openSUSE.
- **Expect ~1–3 stars per good post, not hundreds.** This is a slow build. The posts that
  do well are the ones where someone replies "this explains the bug I've had for months".

---

## F. Verification of this file — 2026-11-10

- Every figure in A and C was diffed against `wiki/SIGNAL-36.md` (lifetime table lines
  180–192, N=100 ablation lines 100–108). They match exactly.
- The `SIG_IGN`-survives-`exec` claim was tested live: a parent with `trap '' 36` exec'd
  python, and the child reported `signal.getsignal(36) == signal.SIG_IGN` → **True**.
- Draft B's four traps were taken from the rendered `arm64.html` page, not from memory.
- **Reddit is unreachable from this network (HTTP 403)**, so subreddit rules could not be
  checked. Read r/termux and r/openSUSE rules before posting; both communities are strict
  about self-promotion. If a subreddit disallows links to your own work, post the
  measurement as text and let people ask for the repo in comments.
