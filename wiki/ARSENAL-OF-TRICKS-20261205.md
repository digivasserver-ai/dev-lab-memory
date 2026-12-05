# The arsenal — every technique this session verified on r12s (2026-12-05)

Owner ask: *"not yet i feel we might need a arsenal of tricks"*. This is the repertoire,
not one tool. Every entry was measured live during the 2026-12-02→12-05 sessions and carries
the command that proves it. Nothing here is theoretical.

## How to read this

Each trick is **capability → the wall that bounds it → the proof → when to use it**. A trick
that has crossed a wall is listed with the wall, not removed.

---

## A. Surviving the environment

### A1. Signal-36 defence
The lab's documented killer (SIGRTMIN+2, default TERM) kills 10-15% of long-lived processes
and 60 spawns give a 99.97% kill chance. Defence: `trap '' 36` as line one, batch probes
(spawn count is the exposure, not length), write atomically (tmp + `os.replace`), retry in
the parent.
**Proof:** the PoC captured the sender live — `traced_perf`, uid 9999, `SI_QUEUE`.
**Use:** every script, without exception.

### A2. Detaching from a dying shell
`nohup … &` is not enough: the shell taking SIGTERM takes its children. `setsid setsid nohup
<cmd> >log 2>&1 </dev/null &` plus `disown` survives.
**Proof:** both metrics processes died with plain `nohup` and survived with `setsid`.
**Use:** anything that must outlive the session.

### A3. Supervision beats detachment
A `setsid` process still dies to signal 36 roughly every 2.5 minutes at 2-3 spawns/minute.
The fix is a supervisor that retries: add the service to `loop_watchdog.sh` SVC_TABLE
(5 fields: `label|pattern|command|name|backoff`) and restart the daemon.
**Proof:** the collector was restarted 4 times in 6 minutes by the watchdog and kept
producing rows.
**Use:** any process you need alive for hours.

### A4. Read the mechanism, never the label
The single highest-yield rule of the session. Inside proot a simulated syscall return is
never evidence; a bind-mounted real file is.
`/proc/self/status` over `id` · a fill test over `findmnt` · `dd` over `stat -f` ·
`adb shell` for anything about the device.
**Proof:** `/tmp` reads tmpfs by `findmnt` and f2fs by a 256 MB fill test. The fill test wins.
**Use:** always.

---

## B. Getting work done under the walls

### B1. Freeze and allow apps (no root)
`pm disable-user --user 0 <pkg>` → `enabled=3`; `pm enable --user 0 <pkg>` → `enabled=1`.
Reversible, no data loss.
**Proof:** 11 never-launched packages frozen and independently re-read; control package
restored.
**Wall:** the device's `grep` (toybox) does not support `\\b` — use `grep -o "enabled=[0-9]"`.

### B2. Privilege without root via Shizuku / rish
uid 2000 shell through Shizuku's API, which is Device Owner with Dhizuku as delegate. That
buys `pm`, `am`, `cmd package install-existing --user`, `dumpsys`.
**Proof:** `moe.shizuku.privileged.api/af.shizuku.manager.admin.DhizukuAdminReceiver` with
`isOrganizationOwnedDevice=true` and exactly one device admin.
**Wall:** `dpm` CLI exposes no DO verb set; `force-network-logs` and `force-security-logs`
answer "logging is not available".

### B3. The verb-dictionary dispatch
A short verb → function registry with one funnel for policy (allow-list → act gate → PII
scan → cache → handler) is a complete language in ~9 words and no parser.
**Proof:** `/root/request-router/router.py`, selftest 22/22.
**Use:** any new automation surface.

### B4. Deny-first authorisation
`/root/devscope/devscope.py` gates every device action; `--force` does not exist. Widening
is a two-line edit in `devices.md`.
**Proof:** 24/24 gate tests.
**Use:** before anything state-changing.

---

## C. Measurement

### C1. Sample vs series
A single read of a moving value is a sample, not a fact. The CPU cap moved ~21×/hour, the
build string changed mid-session, the zram ratio drifted 4.27×→4.77×.
**Proof:** three consecutive metric rows with different `scaling_max` values.
**Use:** quote a timestamp with every cap, build and ratio.

### C2. The recorder + follower
`/root/bin/device_metrics.py` (CSV every 60 s) + `/root/bin/metrics_watch.py` (least-squares
slope, projects memory-to-floor, load-to-danger, cap oscillation, swap thrash; refuses to
grade a run with any unanswered question).
**Proof:** the memory projection moved 28 → 72 min as rows arrived — a slope stabilising.
**Use:** any "is it faster?" question, forever.

### C3. The traps that make a measurement lie
- `pgrep -f` matches the probe itself (7 times this session) — read `/proc` from inside one
  process instead.
- `split(None,4)` on `ps` drops kernel threads (`ARGS` is `[kthreadd]`) — I lost 853 of 991
  rows and nearly reported "memory pressure resolved".
- `dumpsys cpuinfo` is a sliding ~100 s window, so consecutive 60 s `top5` rows repeat.
- a pipe to `tail` returns *tail's* exit code — `git push … | tail && echo OK` says OK when
  the push failed.

---

## D. Getting work published

### D1. Fork → branch → push → PR
`push=false` on upstream is irrelevant; the route needs write only on the head repo, which
is ours.
**Proof:** all six steps verified against our own repo and cleaned back to zero impact.
**Use:** any upstream contribution.

### D2. A commit is not published until it's on the default branch
`main`, not `master`. A push to `master` is live as a ref and invisible to a reader.
**Proof:** the profile reposition existed on `master` while `main` held the old content.
**Use:** every profile/site edit.

### D3. Parity from the API, never from tracking refs
`gh api` and `glab api` against a freshly-resolved SHA. Stale refs produced three false
alarms in one session.
**Proof:** all three false alarms read differently from the APIs.

### D4. Preserve the mode when patching
Python's `open(p,"w")` + `os.replace` writes at the default mode, stripping the execute bit.
`savepoint.sh` went 755 → 644 and the next save point died `Permission denied`.
**Proof:** the failure, then the fix with `stat.S_IMODE` preserved.
**Use:** every script patch.

---

## E. Data

### E1. Reading assistant text
`session_message.data.text` holds user/system/synthetic text; **assistant text is in
`data.content[]`**, a list of parts. Reading `data.text` alone yields 53,166 assistant
messages and 0 bytes — an empty probe that reads as "no assistant text".
**Proof:** 38,018 assistant messages / 50.4 MB recovered from `content[]`.

### E2. Dataset curation for a model that must not be wrong
Three weighted layers: hand-written canonical truth (dominant), pairs from sessions ending
in a VERIFIED/CORRECTED tag, raw pairs after dropping uncorrected refuted claims.
**Proof:** 44 pairs dropped; 126 turns still said "Android 16" and would have been trained on.

### E3. Scrub keeps the shape, drops the value
Replace ids, paths, IPs, tokens and hashes with placeholders. Keep the shape so the model
learns the form without memorising the content.
**Proof:** 7,888 `<SESSION>`, 10,026 `<PATH>`, 0 tokens, 0 real IPs.

---

## F. The walls themselves (an arsenal entry, because knowing them is the trick)

Independent, any one sufficient: `flash.locked=1` · `vbmeta=locked` · `verifiedbootstate=green`
· dm-verity enforcing · SELinux Enforcing · no root (`su` absent at six paths, uid 2000) ·
vermagic exact-match (a `6.1.174` module is refused on `6.1.162`) · `/dev/kvm` Permission
denied despite `CONFIG_KVM=y` · `CONFIG_PROC_KCORE` compiled out · `/proc/kallsyms` EACCES ·
no exec from `/sdcard` · 39-bit TTBR0/TTBR1 with `SW_TTBR0_PAN=y`.

**And the wall that is not a wall:** uncapped CPU. It is capability, not authority — a
uid-2000 shell at 3.11 GHz can do nothing a uid-2000 shell at 1.44 GHz cannot. The proof
that we do not hold it: `restricted_device_performance` was measured inert.

## Evidence tags

- **VERIFIED** (2026-12-02 → 12-05, live): every proof line above.
- **INCONCLUSIVE:** whether any of these compose into a tool that measurably speeds the
  device up. The freeze freed nothing when the apps were never running.
- **NOT CLAIMED:** that this is complete. It is what this session measured; the next session
  should append, not rewrite.
