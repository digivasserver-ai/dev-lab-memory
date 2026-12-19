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

## A2. Re-measurement 2026-12-18 (android mode, read-only) — SUPERSEDES parts of §A

Token re-measured against all three targets with the CURRENT token (rotated 2026-12-05/06):
`gh api repos/<target> --jq .permissions` returns `{"pull":true,"push":false,...}` on
`termux/proot-distro`, `nohajc/termux-adb` and `jackpal/gateway` — **the Nov-27 blocker
record stands**; nothing in this queue is postable, and the 30-second unblock above is
still the only route (issue comments need Issues:write on the target; a fork does NOT
help for comments, unlike the code-contribution route in F-086).

Draft rework status since Nov 27 (files edited 2026-12-16/18; `state.json` still carries
the Nov-27 hashes and is STALE — re-run `gh_contribute.py queue add` before any future
post so the hash-match/idempotency works):

| draft | state 2026-12-18 | verdict |
|---|---|---|
| `proot-distro-567.md` | REWRITTEN 2026-12-16 per the F-086 re-measure rule: leads with the METHOD (a recorded CPU-cap figure is a timestamped sample, never a fact), carries the 2026-12-18 09:25 UTC sample as an example, retracted the refuted "pinned at 1.536 GHz" claim | POSTABLE once authorised; re-measure the sample at post time (its own rule) |
| `termux-adb-43.md` | REFRESHED 2026-12-16; both facts re-verified (USB denied in proot; `emulator-5554` naming on a physical handset); issue still open | POSTABLE once authorised |
| `gateway-android-issue.md` | NEW (2026-12-16) — a **new issue**, not a comment: #52 was closed as fixed by the v1.2.2 netlink fallback, and the fallback still cannot discover Android's policy-table default route (`RTA_TABLE` parsed, then discarded by the `table != rtTableMain` filter). Includes a correction: the Nov "sandbox drops netlink replies" observation was REFUTED by a 2026-12-16 re-test with the bogus-type control — netlink answers; the main-table requirement is the blocker | Needs Issues:**create** capability, not just comment — a comment-scoped token will not post it even when unblocked for the others |
| `gateway-52.md` | SUPERSEDED by `gateway-android-issue.md`, and it carries the now-REFUTED sandbox-drops-netlink claim (#23 of that draft) | **DO NOT POST.** If §A's "do not re-draft these" line is read alone it would send a future session to post this; this row is the correction |

Also re-verified 2026-12-18: nothing was ever posted — `state.json` shows `posted: []` and
the CONTRIBUTED-WORK.md ledger's last entry is the 2026-11-17 aShellYou build record.

**Backlog correction (2026-12-18, `gitprofile_check`):** the "3 repos ahead of upstream"
backlog line is NOT unpushed work in our repos. All three carry local commits on top of
THIRD-PARTY upstreams, so they can never be pushed and are not sync debt:
`/root/UpgradeAll-rules` (dfea8df "Add IzzyOnDroid F-Droid repository hub", origin =
DUpdateSystem/UpgradeAll-rules), `/root/aoooa-webadb` (e654748 ADB-command-reference docs,
origin = aoooa101/aoooa-webadb), `/root/pg_listen` (18b384c initial import, origin =
supabase/pg_listen — import commit, not a contribution). The first two are potential
fork→PR contribution candidates under F-086 (content review pending — the two upstream
gates: does it help the project, and does upstream already have it); pg_listen is not.
`/root/UpgradeAll` also sits on fork branch `docs-arm-build` (2 docs commits, myfork
remote set) — unpushed, content unreviewed, left alone. DEFECT-63's credential-strip
holds: zero remotes carry a credential anywhere in the 90-repo inventory.

**F-086 candidate review (2026-12-19, VERIFIED against upstream via `gh api`):** the three
"repos ahead" local commits were reviewed against the two F-086 gates (helps the project;
upstream doesn't already have it):

| candidate | gate 1 (helps project) | gate 2 (upstream lacks it) | verdict |
|---|---|---|---|
| `UpgradeAll-rules` dfea8df — IzzyOnDroid F-Droid hub + TwoFactorAuthenticator_Izzy rule | PASS-leaning: IzzyOnDroid is a major F-Droid repo builder; hubs are this repo's established pattern (14 hub files upstream) | **SUPERSEDED — see verdict**: no `IzzyOnDroid.json` in the MASTER tree, but the contribution already landed in the DEV schema | **ALREADY DELIVERED — NO ACTION.** Our own PR **#213** (digivasserver-ai, "Add IzzyOnDroid F-Droid repository hub" — same title as local dfea8df) was closed 2026-11-24 as superseded by xz-dev's PR **#217** ("Generate an Izzy-capable catalog without changing the legacy feed"), **MERGED the same day**. xz-dev's comment: the contribution was ported to the Android-facing dev schema "preserving the app and hub IDs"; it is deliberately absent from the master-schema catalog so signed 0.20.1 shows no unusable entry; compatible clients use the generated `rules-v2.json`. Re-verified live 2026-12-19 via `gh api search/issues ... is:pull-request` + PR files/comments |
| `aoooa-webadb` e654748 — ADB_COMMANDS.md (215 ln) + DEVICES.md (60 ln) + README excerpt | **FAIL on DEVICES.md** (lab-specific device profiles — serves the lab, not the project); the command reference is generic but the project is 3-star, bilingual (CN conventions), 0 open issues/PRs | PASS — no equivalent docs upstream (root listing checked live) | **LEAVE LOCAL / LOW PRIORITY**: device-profile half is out; a minimal, convention-matched docs PR is possible but the effort/credibility ratio is poor |
| `UpgradeAll` docs-arm-build — maintainer bio + FUNDING/CONTRIBUTING "sponsor-worthy" | **FAIL** — self-promotional content (personal contacts) in a third-party README | n/a | **DO NOT CONTRIBUTE** — branch stays local; reason recorded |

Posting remains blocked regardless (token: `pull`-only on all three targets — re-verified
2026-12-19); with candidate #1 already delivered, **no fork→PR work is outstanding** from
this review.

**Process lesson (2026-12-19, the near-miss):** the first-pass review judged candidate #1
"CONTRIBUTION-WORTHY, REWORK REQUIRED" because its gate-2 check looked at the master tree
(`rules/hubs/`) and the issue tracker but NOT the PR list — despite this queue's own standing
rule requiring "the issue tracker, the PR list and the current source." The PR-history search
(`is:pull-request`) is what surfaced #213 (ours, closed as superseded) and #217 (the merged
port) — and prevented a duplicate PR to a repo that had already merged the contribution in a
different schema. Two durable rules: **(1)** gate 2 must search closed/merged PR history, not
just the current tree — a merged contribution can live in a schema other than the one being
checked (dev catalog vs master tree here); **(2)** when a local commit's title matches an
upstream PR title, check that PR before anything else.

**Public-site counterpart (2026-12-18, VERIFIED):** the live github.io site carried the
REFUTED gateway claim in its community section ("netlink replies dropped, proved via a
bogus message type") and presented #52 as an open contribution target. Fixed in
`digivasserver-ai.github.io` commit `3fdfddf` on `main` (pushed + verified from the
fetched ref): the bullet now states #52 is closed as fixed, gives the real finding
(RTA_TABLE parsed then discarded by the main-table filter), and explicitly marks the
November sandbox-netlink observation as refuted and not claimed. Also 1.537→1.536 for
consistency with the site's own performance section. Local clone:
`/root/digivasserver-ai.github.io` (public repo, token via `gh auth setup-git`, never
in the remote URL). Stale-marker sweep of all 7 pages: otherwise clean.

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

## Current state, re-verified 2026-12-16 (owner ask: "continue contributions")

### Content: all three drafts refreshed against today's upstream + device state

| target | live state | draft | sha256[:16] | change |
|---|---|---|---|---|
| `jackpal/gateway` | **#52 CLOSED as fixed** — jackpal implemented the netlink fallback in **v1.2.2** (2026-11-26), issue closed 2026-11-30 | `drafts/gateway-android-issue.md` (NEW issue, replaces the obsolete #52 comment `gateway-52.md`) | `d203118d4719b319` | Live-tested v1.2.2 on this device: the fallback works on Linux but **cannot find Android's default gateway in ANY environment** — `parseLinuxNetlinkDefaultRoutes` requires `table == rtTableMain`, Android's default is policy-table tagged (`RTA_TABLE=1055`, `rtm_table` saturated at 252/RT_TABLE_COMPAT) and gets parsed-then-discarded. Inside the proot the failure misreports as "can't access /proc/net/route". IPv6 works (asymmetry). The Nov "netlink replies dropped in sandbox" claim is **REFUTED today** (bogus-type control got its NLMSG_ERROR; dump returns 796 bytes) and is NOT in the new draft. Probe sources + hashes: `/root/artifacts/upstream-contributions/2026-12-16/` |
| `termux/proot-distro#567` | **open**, 19 comments, unchanged since 2026-11-09 | `drafts/proot-distro-567.md` (rewritten) | `7c4a48c71bf34052` | The refuted "pinned at 1.536 GHz" numbers are gone; rewritten to the durable finding — **a cap figure is a timestamped sample** — with today's live sample (22:55 UTC: cpu0 1728000/1959000, cpu4/7 2304000, `low_power=1`, `restricted=1,1`, `energy_aware`; the cap moved again since this morning). Both /proc traps re-verified. |
| `nohajc/termux-adb#43` | **open**, 12 comments, last activity 2025-12-17; README (52 lines) has **no** environment-check section — gate 2 holds | `drafts/termux-adb-43.md` (refreshed) | `06a865b7fc43cbb5` | Both facts re-verified 2026-12-16. One correction: the `ss` citation replaced with `getprop service.adb.tcp.port` (ss returns EMPTY inside a proot — `/proc/net/tcp` denied — and an empty probe is not evidence). |
| `termux/termux-tasker` | 4 candidates probed 2026-11-27 | none | — | **Deprioritized**: candidate scores ≤ 0, question-type issues (#24 checkbox question, #110 usage question) — no evidence-backed contribution angle. Re-probe only if a real defect appears. |

### Credential: the 12-04 conclusion needs one precision added

The 12-04 test proved fork→branch→push→PR end-to-end **on our own repo**. What it did not
(and cannot) prove is the final step on a THIRD-PARTY base: `POST /repos/{base}/pulls` acts
on the base repo, and a fine-grained PAT **cannot be granted any permission on a repository
its owner does not administer** — that is inherent to the token class, not a scoping
mistake. Today's permissions check confirms all three targets are `{"pull":true,"push":false}`.

So the accurate state is: **push-to-fork works; issue/comment/PR-create on upstream does
not.** The unblock remains one owner action, ~30 s, and the 11-27 doc's option 2 is the
right one: a **classic PAT with `public_repo` scope** (works across all public repos
regardless of ownership) into `/root/.profile` only. A fine-grained PAT cannot be extended
to third-party repos at any scope.

### What posting looks like once the credential lands (order matters)

1. `gateway-android-issue.md` — NEW issue (highest value: verified mechanism + fix directions in a just-released version; the maintainer was responsive on #52 — implemented within a day of the suggestion)
2. `proot-distro-567.md` — comment (issue open, content re-measured today)
3. `termux-adb-43.md` — comment (issue open a year, README suggestion still novel)

All three carry their own reproduction and current-date verification; none claims anything
not measured today.

## Current state, re-verified 2026-12-18 09:25Z (W1 triage of the accelerator plan)

- `proot-distro-567.md` — **refreshed**: today's sample `cpu0 1728000/1959000`,
  `cpu4 2304000/2592000`, `cpu7 2304000/2900000`, `low_power=1`, `restricted=0,1`
  (capped again; the draft's thesis holds). Added a caveat that the two `settings` lines
  must run over `adb shell` in a proot (`/system/bin/settings` is not executable there).
  New sha256 prefix `30cfaabde63cf222` (was `7c4a48c71bf34052`).
- `termux-adb-43.md` — **all five facts re-verified**: `/dev/bus/usb` denied; `termux-usb`
  → `app_process: Operation not permitted`; `service.adb.tcp.port=5555`; `adb devices -l`
  shows `emulator-5554 … product:r12sxxx device:r12s`; `ro.product.device=r12s`.
  Hash unchanged `06a865b7fc43cbb5`.
- `gateway-52.md` — **remains dropped** (#52 closed as completed 2026-11-30, fix in
  v1.2.2); the replacement `gateway-android-issue.md` (table-1055 parse bug) stands.

### Post attempt 2026-12-18 — the wall is the credential, measured

- `gh issue comment 43 --repo nohajc/termux-adb --body-file …` →
  **`GraphQL: Resource not accessible by personal access token (addComment)`**
- `gh gist create --public …` → **HTTP 403 (gists)**
So the token has contents-write on our own repos only: no `Issues: write`, no gist scope.
**Content is ready; delivery needs an owner-side token change.** Unblock: a fine-grained PAT
with **Issues: write** on `nohajc/termux-adb`, `termux/proot-distro`, `jackpal/gateway`
(and optionally `Gists: write`), then `gh issue comment <n> --repo <repo> --body-file
/tmp/opencode/<draft>.body`.
