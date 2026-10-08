# Session Notes: 2026-10-07 → 2026-10-08

## Summary

Three threads, in order: an **inventory** of everything wired into the dev lab
(which found the lab half-dead), the **repair and extension of supervision** over
the background services, and a **toolchain repair + Firebase Hosting attempt**
that ended blocked on authentication. Every claim below was tested rather than
asserted; two of my own earlier claims were corrected during the session.

## Activities Completed

### 1. Integrated-program inventory (`INTEGRATED.md`)
Created `/root/dev-lab-memory/INTEGRATED.md` (252 lines, 12 sections) answering
*"what is connected?"* — complementing `MASTER_MAP.md`, which answers *"how does
data flow?"*. Sections: skills, MCP servers, memory wiring, webhook runner, the
17 Digivas APK connectors, background services, cloud stores, ADB tooling, build
toolchain, integration endpoints (names only), one-word commands, known-broken.
Every count cross-checked live: skills 25, webhook scripts 6, automations 2,
connectors 17 (matching the app's own `15/17`), services alive 2, dead pidfiles 6.

Corrections discovered while building it:
- `screen_buffer.sh` is an **on-demand `start`/`stop` tool**, not a service — I had
  counted its idle dead pidfile as a failure, which inflated the damage **and hid
  `devlab_watch`, which was genuinely down.**
- `cloudflared` is **absent** yet the APK has a `cloudflare` connector `pgrep`-ing
  for it, so that connector can never go green. `mega` CLI is also absent — Mega
  runs through the custom `mega_cli.py`.

### 2. Background outage found and restored (DEFECT-15)
Liveness was tested with `kill -0` on each pidfile pid — never `[ -s pidfile ]`,
which is non-empty precisely while its process is dead.

**6 of 8 services were down**, with stale pidfiles naming dead pids. Consequences
already felt:
- `hc_ping.log` last written **2026-10-06 13:50** → **33h29m with no external heartbeat**;
  every one of those last entries was `DOWN … failing: autoconnect`.
- `endpoint_sync.log` dead since **2026-10-06 13:40** → no auto-reconnect, which is
  *why* ADB dropped mid-session and had to be re-established by hand.
- **The `loop_watchdog.sh` built to fix DEFECT-39 was itself not running.**

All six restarted with the lab's documented detach form and verified by `kill -0`.
Proof the heartbeat actually left the box: `2026-10-07T23:20:03 UP auto 2319 |
mapper=up receiver=up autoconnect=up adb=device scan=25m (ping=200)` —
**healthchecks.io returned HTTP 200.** A local log write would not have proved that.

**Root cause:** five services had **no restart path at all**. `boot_tasks.sh` revives
only the mapper, `devlab_init.sh` revives mapper **and** relay (I initially read this
wrong and claimed it revived only the mapper — corrected after reading the file),
and `loop_watchdog.sh` supervised only mapper + relay.

### 3. Two more bugs found while fixing (DEFECT-16, DEFECT-13)
- **DEFECT-16 — the watchdog deleted its own pidfile the moment it daemonised.**
  `setup_watchdog_pidfile` writes `echo $$ > pidfile` then `trap 'rm -f pidfile' EXIT`,
  and `main()` does `supervision_loop &` + `exit 0` — so the parent's trap removed the
  file it had just written while the child lived on. `--status` reported *"not running"*
  for a healthy watchdog (**false-unhealthy**, the inverse of DEFECT-39's false-healthy),
  **and the duplicate guard was unreachable dead code** — repeated starts would have
  stacked supervisors. Fixed: clear the parent's trap, record the child's pid.
  Verified: pidfile `15873` + `kill -0` passes, `--status` and `ps` agree, and a second
  `--daemon` prints `already running … not starting a second copy`.
- **DEFECT-13 recurred — on me.** I ran `pkill -f 'loop_watchdog.sh --daemon'` and it
  killed **my own shell**, because the literal pattern was in my own command line, even
  though this file already documents the hazard. The bracket trick (`loop_watch[d]og`)
  did not help either, because the same command also contained the plain literal. The
  reliable discriminator is `ps -eo ppid,args | awk '$2==1'` — a `setsid` orphan has it,
  the asking shell does not. Recorded as **SELF-INFLICTED, not fixed.**

### 4. Supervision extended from 2 to 7 services
`loop_watchdog.sh` rewritten around an `SVC_TABLE` covering mapper, relay, `hc_loop`,
`endpoint_sync`, `autoconnect`, `inbox_watch`, `devlab_watch` — everything but itself.

- **Detection switched from pidfile to pattern** (`pgrep -f`), because three of them have
  **no pidfile at all** and DEFECT-16 showed a pidfile can vanish while its process lives.
  The three services that do write their own keep owning theirs — the watchdog never
  writes them, so `boot_tasks.sh` / `devlab_init.sh` / `master_map.sh` still see truth.
- **Per-service backoff** prevents a restart storm (`hc_loop` capped at 300s so a broken
  heartbeat cannot spam healthchecks.io).
- **Single `setsid`, not double**: `setsid setsid … &` forks, so `$!` would name an
  already-exited wrapper → guaranteed stale pidfile → storm.
- `--status` now prints every service with its pid plus `N/7 up` — **the cheap liveness
  pass the DEFECT-15 lift asked for, and the only thing here that answers
  *"is anything scheduled at all?"***

**Tested, not asserted:**
- *Kill test* — `inbox_watch` killed `-9` (12388) → `23:30:03 DOWN` → `23:30:06
  restarted OK (pid 27255)` → `--status` back to `7/7 up` with a new pid.
- *Backoff test* — killed again 41s later; held `DOWN` at 23:31:01 (inside the 60s
  window), restarted **23:31:07 = 64s** after the previous attempt.

Also corrected **in the generator**: `master_map.sh` issue 6 still claimed
`NO SUPERVISOR`. Editing `MASTER_MAP.md` would have been silently reverted within 30
minutes because `map_storage_loop` rewrites it — so the generator was edited and
re-run; stale-claim count now **0**. `MEMORY.md` gained a resolution bullet so future
sessions no longer read *"a cheap frequent supervisor"* as a missing piece.

### 5. node / npx repaired, 13 Firebase skills installed
Two **separate** bugs with one symptom:
1. `libcares2` not installed → `node: libcares.so.2: cannot open shared object file`.
   Fixed `zypper --no-refresh in libcares2` → **node v24.18.1**.
2. `npm`/`nodejs` **not installed** → `/usr/bin/{npm,npx}` are 67 KB libalternatives
   wrappers needing `npm-default`/`npx-default`. Fixed `zypper in npm-default`
   (pulls `npm24` + `nodejs-default`) → **npm/npx 11.16.0**.

> **Correction:** my earlier note said *"Fix = `zypper in libcares2`"*. Necessary but
> **not sufficient** — trusting it would have left `npx` dead.

Then `npx skills add firebase/agent-skills -y --json` → RC=0, **13/13** skills in
`/root/.agents/skills/` (copy mode, every one with `SKILL.md`), integrity in
`/root/skills-lock.json` (13 × `computedHash`), all `gen: safe` / `socket: 0 alerts` /
`snyk: low`. Only **1 of 13** registered with the `skill` loader initially — the other 12
surfaced later via `system-update`; `SKILL.md` was read directly in the interim.

### 6. Firebase Hosting setup — BLOCKED on authentication
`firebase-tools` **15.32.1** installed. Then: `login:list` → **`No authorized accounts`**,
`projects:list` → **`Failed to authenticate`**. No `firebase-tools.json`, no gcloud ADC,
no service account, no `FIREBASE_*` env anywhere locally.

An exhaustive local search for the target project **`coffee-spark-ai-barista-8d8b9`**
returned **0 matches** — no barista/coffee/spark codebase exists (only false positives:
pygments `coffee.py`, `cybercafe.fnt`, coffeescript mime). The sole Firebase artifact on
the device is `/root/UpgradeAll/app/google-services.json`, which belongs to a
**different** project (`upgradeall-zero` / `net.xzos.upgradeall`).

`firebase` org surveyed: **103 repos**, only **one** mentions Hosting
(`apphosting-adapters` — an experimental CLI addon, *not* a deployable app); no official
Hosting app template exists. Web candidates: `quickstart-js`, `codelab-friendlychat-web`,
`friendlyeates-web`, `snippets-web`.

**Nothing was deployed, no app was registered, `firebase use` was not run.** Recorded
`RECORDED — BLOCKED`, not as done.

**aapt2 (asked about, found already fine):** Termux aarch64 aapt2 **works**
(`2.20-android-16.0.0_r4`) and `build_apk.sh` already uses it (line 59 `AAPT2=$PREFIX/bin/aapt2`).
The SDK's own `build-tools/{34,36}/aapt2` **cannot execute** — x86-64 binaries wanting
`/lib64/ld-linux-x86-64.so.2`, absent here. The pipeline is green; only the SDK copy is broken.

### 7. Cross-session note relayed
Appended `## 2026-10-08T00:06:41Z — aapt2 state on this aarch64 box` to `INBOX.md` for the
other LLM working on aapt2, with explicit **Do not repeat** guardrails. Detected by the
`inbox_watch.sh` service restored earlier: `NEW INBOX SECTION … (sections: 64 -> 65)`.

### 8. Savepoint and post-savepoint doc fixes
`savepoint.sh` → `SAVEPOINT 20261008_002836`, tag → `1323672`, tarball
`/sdcard/Download/terminal-backup-20261008_002836.tar.gz` (**45,449,773 B, 3021 files**,
`gzip -t` OK).

Verification caught three issues:
1. **My `npx skills add firebase/agent-skills` PLAYBOOK table had never landed** — that
   edit failed with *"Found 2 matches"* and was never retried, so the whole node/npx finding
   was undocumented. Rewritten (10 rows).
2. **`### Android Skills Issues Fixed` existed twice**, once as an empty 0-row skeleton.
   The empty duplicate was removed.
3. **Refs were a moving target**: `github --check` showed `875 commits / 3 uncommitted`,
   then `gitlab --check` seconds later showed `877 / 0` — the mapper loop was committing
   live. Re-ran to convergence rather than trusting the first reading.

## Key Findings

- **A dead loop is the quietest failure in this lab, and it is not hypothetical.** Half the
  scheduling layer was gone for 33 hours while every individual check still passed
  (`Everything up-to-date`, fresh pages, exit 0), because nothing asks *"is anything
  scheduled at all?"*
- **Pidfiles are unreliable in both directions** — stale (non-empty, process dead) and
  missing (process alive). Neither `[ -s pidfile ]` nor a bare `kill -0` on it is sufficient;
  pattern detection is robust here.
- **The supervisor had no supervisor, and could not have caught the outage anyway** (it
  covered 2 of 8). Coverage is now 7 of 8; the eighth — the watchdog itself — still has no
  supervisor, and `boot_tasks.sh` restores only the mapper on a cold boot.
- **Two bugs can share one symptom.** The documented `libcares2` fix was real but left
  `npx` dead; a second, unrelated package (`npm`) was also missing.
- **A pidfile can be deleted while its process lives on** (DEFECT-16) — the exact inverse
  of the stale-pidfile hazard the lab already knew about.
- **Editing generated output is not a fix.** `MASTER_MAP.md` is rewritten every 30 minutes;
  only editing `master_map.sh` survives.
- **Firebase is fully gated on authentication**, and this device holds no credential for it —
  the project exists only on Google's side.

## Recommendations

1. **Close the 8th gap**: add the watchdog's liveness to the `hc_ping` heartbeat so its death
   reports `DOWN` to healthchecks.io instead of being invisible, and add it to `boot_tasks.sh`
   so a cold boot restores all 8 rather than 1.
2. **Extend `loop_watchdog` coverage further** — it still does not know about `demo`,
   `fallback_hold` (one-shot, correctly excluded) but should be reviewed if any new long-lived
   service is added: the table is the single place to register it.
3. **Reconcile the signal-36 contradiction**: `master_map.sh` issue 5 still says *root cause
   UNVERIFIED* while `MEMORY.md` says *ROOT CAUSE FOUND (`traced_perf`)*. Two always-on docs
   disagree; I did not change it because verifying that claim was out of scope.
4. **To unblock Firebase**: run `npx -y firebase-tools@latest login --no-localhost`, then
   `firebase use coffee-spark-ai-barista-8d8b9`, register the app, fetch config via
   `apps:sdkconfig`. No app codebase exists locally, so one must be cloned or scaffolded.
5. **Do not repoint `build_apk.sh` at the SDK aapt2** — today that would break the one
   working path.

## Files Created/Modified

- `/root/dev-lab-memory/INTEGRATED.md` — **created**; skill inventory later expanded to
  *38 in two locations* (25 global Android + 13 project Firebase)
- `/root/dev-lab-memory/PLAYBOOK.md` — DEFECT-15 (→ FIXED), DEFECT-16 (→ FIXED), DEFECT-13
  recurrence note, *Supervision extended from 2 to 7* table (9 rows), *npx skills add*
  table (10 rows), empty duplicate heading removed
- `/root/dev-lab-memory/MEMORY.md` — supervisor-resolution bullet
- `/root/dev-lab-memory/MASTER_MAP.md` — regenerated (issue 6 corrected at source)
- `/root/dev-lab-memory/INBOX.md` — aapt2 note for the other session
- `/root/dev-lab-memory/SESSION_NOTES_20261008.md` — this file
- `/root/loop_watchdog.sh` — `SVC_TABLE` (7 services), pattern detection, backoff, `--status`
  liveness pass, DEFECT-16 pidfile fix, `$BASHPID` logging fix
- `/root/master_map.sh` — open issue 6 rewritten
- `/root/skills-lock.json` — **created** by the skills installer (13 hashes)

## Session ID
Not captured this session (no session-listing tool available; not fabricated).

## Date
Thu Oct 08 2026
