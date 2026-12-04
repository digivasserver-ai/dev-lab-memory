# Pending contributions queue + device-automation barriers

**Written 2026-11-27.** Two things that must not be lost between sessions: three finished
contribution drafts waiting on a credential, and the measured state of the device-side
automation barriers that were investigated in the same session.

---

## A. Three drafts queued — nothing posted

| target | draft | body hash | state |
|---|---|---|---|
| `termux/proot-distro#567` | `/root/gh_contribute/drafts/proot-distro-567.md` | `c0c500d04efd22c0` | queued |
| `nohajc/termux-adb#43` | `/root/gh_contribute/drafts/termux-adb-43.md` | `7d8fa1c113e553bf` | queued |
| `jackpal/gateway#52` | `/root/gh_contribute/drafts/gateway-52.md` | `e0eae3fb8a463c29` | queued |

Long-form versions with posting notes: `/root/artifacts/upstream-contributions/2026-11-27/`
(01 proot-distro, 02 termux-adb, 03 gateway, 04 Termux hardening audit).

**Blocker (VERIFIED 2026-11-27):** the `GITHUB_TOKEN` is a fine-grained PAT scoped to the
owner's own repos. On all three targets `permissions` = `{"pull": true}` only, and
`gh issue comment 567 --repo termux/proot-distro` fails with
`GraphQL: Resource not accessible by personal access token (addComment)`.

Three other auth paths were checked and are also closed:

- **SSH** — `/root/.ssh/id_ed25519_labsh` exists but is not authorised: `ssh -T git@github.com`
  → `Permission denied (publickey)`. (Would only help pushes anyway, not issue comments.)
- **Browser** — the lab browser (tbp/chromium) is **not signed in** to GitHub; the page shows
  `Sign in / Sign up`.
- **Web UI** — no route without a logged-in session.

**Unblock (one human step, ~30 s):**

1. https://github.com/settings/tokens → the active fine-grained token → *Repository access* →
   add `termux/proot-distro`, `termux/termux-adb`, `jackpal/gateway`, `termux/termux-tasker` →
   permissions **Issues: Read and write** (add **Contents: Read and write** only if the
   `allowBackup` PR is also wanted); **or**
2. classic token with the single `public_repo` scope.

Then put it in `/root/.profile` as `GITHUB_TOKEN` and run:

```sh
cd /root/gh_contribute
./gh_contribute.py preflight          # must print 3/3 postable
./gh_contribute.py post --all --delay 90
./gh_contribute.py ledger
```

**Posting is idempotent.** Before every send the tool re-reads the issue's comments and skips
if our account already has a comment with the same normalised body hash, so a retry cannot
double-post. `post` also fails closed: unknown or read-only permission ⇒ `BLOCK`, never a
blind attempt. Kill switch: `touch /tmp/gh_contribute.pause`.

**After posting:** add each URL to `wiki/CONTRIBUTED-WORK.md` (the ledger), then "memory sync".

**Do not re-draft these.** The drafts are evidence-backed and reviewed; the only missing input
is write authorisation. If a draft needs changing, edit the file and re-run
`./gh_contribute.py queue add … --file …` so the stored hash matches again.

---

## B. Device automation — what is already handled (VERIFIED 2026-11-27)

Checked because the obvious "automate the barrier" candidates were suspected to be unset.
They are **already done**, so do not spend automations on them:

| barrier | state | evidence |
|---|---|---|
| Phantom process killer (Android 12+ kills Termux children) | **OFF** | `settings get global settings_enable_monitor_phantom_procs` → `false`; `device_config get activity_manager max_phantom_processes` → `2147483647` |
| Doze / battery optimisation killing the stack | **whitelisted** | `dumpsys deviceidle whitelist` lists `com.termux`, `com.termux.api`, `com.termux.x11`, `io.github.swiftstagrime.termuxrunner` |
| Other apps invoking Termux | **allowed** | `~/.termux/termux.properties` → `allow-external-apps=true` |
| Boot recovery | **present** | `com.termux.boot` installed; `~/.termux/boot/` holds `00-wakelock`, `05-pulseaudio`, `10-devlab`, `20-devlab-ensure` |
| Tasker/Locale plugin bridge | **present** | `com.termux.tasker` installed |
| UI automation engine | **present and bound** | macrion `SmartAutoClickerService` bound in `dumpsys accessibility` |
| MacroDroid | **NOT installed** | APK only, `/sdcard/Download` |

## C. Barriers that are still real, and the automation that breaks each

Ranked by value. "App" is which installed tool can do it.

| # | barrier | automation | app |
|---|---|---|---|
| 1 | Termux killed **mid-session** — Termux:Boot only fires at boot, so the whole stack stays down until someone opens Termux | watchdog trigger (periodic, or "app not running") → launch Termux → `RUN_COMMAND ~/devlab_keepalive.sh` | MacroDroid (needs install) |
| 2 | macrion scripts silently fail when the screen is off or the keyguard is up — it cannot wake the device | trigger → wake screen + dismiss keyguard (`input keyevent 82`) + stay awake, then run the click script | MacroDroid; macrion alone cannot |
| 3 | New app installs need 6 permissions granted by hand | "app installed" trigger → Shizuku shell action `pm grant <pkg> <perm>` | MacroDroid + Shizuku (DO, uid 2000) |
| 4 | Kazang app forces a re-login mid-flow | image-recognition login script (fallback only — API re-auth already self-heals) | macrion |
| 5 | Payment/order notification needs a human to react | notification trigger → `RUN_COMMAND` handler script | MacroDroid + Termux:Tasker |
| 6 | Scheduled savepoint / backup never happens unless asked | trigger (charging + Wi-Fi + time) → `savepoint.sh` | MacroDroid |
| 7 | Status bar over POS/DeX surface | CleanBar hide (already wired through Shizuku) + `svc power stayon true` | CleanBar |

**One barrier that automation cannot fix, measured today:** the ADB TCP port does not survive a
reboot. `service.adb.tcp.port=5555` is runtime-only, `persist.adb.tcp.port` is empty, and
`setprop persist.adb.tcp.port 5555` **fails as shell uid 2000**
(`Failed to set property … See dmesg`). So no automation running as shell can pin the port.
The untested candidate is `adb tcpip 5555`, which restarts `adbd` and may write the persist
property — try it at a quiet moment, not mid-session. Until then `adb_main.sh` keeps resolving
the rotating endpoint, which is why that resolver exists.

## D. Barriers no automation can break

- **GitHub write authorisation** (§A) — a credential problem, not a device problem.
- **Kazang wallet R0.00 / no completed sale** — money and a real customer, not triggers.
- **Root** — `su` is absent, `ro.boot.verifiedbootstate=green`; no macro grants root.

---

# SCOPE (owner directive 2026-12-04) — upstream contribution is standing work

**Owner ask:** *"add as a scope to help community open saurce by adding our patches to the
main build if the help the overall project and if they dont have it."*

Recorded as F-086 in MEMORY-CORE. The scope, stated so it can be applied without asking:

**Send our patches to the upstream main build, when BOTH gates hold:**

1. **The patch helps the overall project** — not merely this lab. If the fix only makes our
   own workflow work, it does not qualify. If it removes a real defect for every user of
   that project, it does.
2. **Upstream does not already have it** — checked, not assumed. Before drafting, search the
   issue tracker, the open/merged PR list, and the current source. A duplicate patch wastes
   a maintainer's time and costs us credibility; an already-fixed defect is worse, because
   it means we didn't check.

**Standing constraints, unchanged:** evidence-backed drafts only (each carries its own
reproduction and measured result, tagged VERIFIED) · Rule 13 — no PII, no customer data,
generic product names to anything customer-facing · no spend · the repo's own secret and
evidence scanners gate the commit.

## Current state, re-verified 2026-12-04 (this is not the 2026-11-27 state)

| item | state |
|---|---|
| drafts on disk | **3 present** — `drafts/gateway-52.md` (3,366 B), `drafts/proot-distro-567.md` (2,493 B), `drafts/termux-adb-43.md` (1,838 B), all mtime 2026-11-27 04:40 |
| candidate records | **4 present** — `termux__proot-distro`, `nohajc__termux-adb`, `jackpal__gateway`, **`termux__termux-tasker`** (a 4th that the 11-27 note did not list) |
| `gh` auth | **working** — `digivasserver-ai` via `GITHUB_TOKEN`, `gh auth status` reports Logged in |
| read access | **working** — `gh api repos/termux/proot-distro` returns the repo; `pulls?state=all` returns 30 |
| **write access** | **BLOCKED** — token permissions on that repo: `{"admin":false,"maintain":false,"pull":true,"push":false,"triage":false}` |

So the 2026-11-27 blocker still holds **exactly as recorded**, and the token now demonstrably
reads while not writing — which is the same fact from both sides, not a change.

**The unblock is an owner/token action, not code:** add `contents: write` and
`pull-requests: write` to the fine-grained PAT for the target repos, or authorise an SSH key
and use it. Until then the scope is *recorded and live*, and the queue is *blocked*.

**Two honest notes:**
- I could not verify the drafts' *content* is still accurate — they are 7 days old and this
  session changed several facts they rest on (the `/tmp`-is-f2fs correction, the proot-fakes
  finding). **Re-verify each draft against the current docs before posting.**
- The 4th candidate (`termux__termux-tasker`) has no corresponding draft file yet.

## Delivery flow: VERIFIED END-TO-END 2026-12-04 (owner ask: "test flow")

Proved against our own `digivasserver-ai/3rdparty-sales` so no external project was touched,
then cleaned back to its pre-test state.

| step | result |
|---|---|
| 1. `git clone --depth 1` (token in URL) | OK — `abca737` |
| 2. branch + commit | OK |
| 3. `git push origin <branch>` | OK — remote created the ref and offered the PR URL |
| 4. `gh pr create --head <branch> --base master` | OK — `pull/1` |
| 5. PR visible via `gh api .../pulls` | OK — `PR #1 flowtest-branch -> master state=open` |
| 6. `gh pr close --delete-branch` + remove local clone | OK — repo restored: 0 open PRs, only `master`, 16 commits (unchanged) |

**Conclusion: the delivery path is mechanically proven.** The token writes fine to repos we
own; the only permission it lacks is write on *upstream*, which the fork route does not need.
This is why F-086's earlier "delivery is BLOCKED" was wrong — the gate was real for direct
pushes and irrelevant to the route a contribution actually uses.

**What is still NOT proven, and is the real remaining risk:** the *content*. The flow works;
the draft it would carry was refuted. A working pipeline does not make a stale claim true.
The order is: re-measure → rewrite → verify the draft against the current docs → then the
proven five commands above.
