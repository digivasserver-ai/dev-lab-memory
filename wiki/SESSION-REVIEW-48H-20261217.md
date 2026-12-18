# 48-hour session review — 2026-12-15 22:05Z → 2026-12-17 22:10Z

Owner ask: *"i need you to go through session records over the last 48h."* This is the review.

## Method (and one schema trap worth keeping)

Source: `/root/.local/share/opencode/opencode.db`, read-only (`mode=ro`), tables
`session_v2` (16 102 rows) + `session_message` (types: user 27 911, assistant 65 667,
system, synthetic, idle, model/agent-switched). **The legacy `session` table is dead** —
8 rows, last `time_updated` 2026-10-03, while the DB file is touched every minute. A first
pass that queried `session` returned **0 sessions for 48 h**; the correct answer was 50.
Empty probe ≠ zero (F-012). Assistant text lives in `data.content[]` parts, user text in
`data.text` — same split as `CORPUS-BOTH-SIDES-20261205.md`.

## Inventory

**50 sessions** touched in the window: **39 are relay children** (title `relay <parent>`,
model nemotron-3.5-lightning-free, spawned by the in-house relay), **11 are not**.
By agent: android 3 · build 3 · admin 4 · dev-unlimited 2 · none/relay 38.

| session | agent | span (UTC) | what it is |
|---|---|---|---|
| `ses_d870367d9` | build | 12-15 09:15→23:48 | smartwatch investigation (mostly pre-window; tail = stale-session scrub) |
| `ses_d858e91f` | dev-unlimited | 12-15 16:03→12-16 11:08 | PureShell review; tail = ShizuWall references (LAB-A35, 4.7.2) |
| `ses_d83bea597` | admin | 12-16 00:29→08:18 | **social automation kill** |
| `ses_d82103a0` | admin | 12-16 08:19→12-17 19:51 | profile fixes → rish relay → PureShell focus → GPU/battery → **re-tasking** |
| `ses_d81d101f5` | android | 12-16 09:28→09:33 | "fix dns" — corrected diagnosis |
| `ses_d81b9d4f4` | build | 12-16 09:54→12-17 17:44 | **PureShell → Maven Central publishing** (90 owner turns, 12.0 M in) |
| `ses_d7af92e3` | android | 12-17 17:22→now | firmware changelog verification + F-065 correction (this session) |
| `ses_d7a5b1be9` | admin | 12-17 20:15→21:59 | **outreach campaign — started, not set up** |
| `ses_e11f60ab` | android | 11-18→12-17 22:02 | long-lived build session; in-window traffic is **309 relay messages** |

## Threads

### 1. PureShell — the dominant thread of the window (and it shipped)

- 12-15/16: review by dev-unlimited; CI leg `Verify PureShell / Verify Bundled Shell (arm64)`
  **failing after 3 m** (owner-reported, not re-checked here).
- 12-16: Maven Central publishing saga — three GPG keys (UID trap: `hello@digivas.io` vs a
  GitHub address), the passphrase pasted as the whole script and unrecoverable, the
  namespace needing a **DNS TXT proof** (`eoddbjm6th…`, "verified"), a **plaintext Portal
  token PDF on `/sdcard/Documents/`** (deleted 12-16 13:15 + `/sdcard` sweep + a stray copy
  in `/tmp/opencode` caught and deleted), Portal token moved to `/root/.secrets/central.env`.
- Deployment `ebffbda0-65a4-408c-97bd-650e4d51e7f7`, namespace `io.github.digivasserver-ai`,
  Portal state **Published** (session's own record, 12-17 08:05).
- **VERIFIED live 2026-12-17 22:0xZ:** `repo1.maven.org/.../pureshell/1.3.0-rc1/` serves
  `pureshell-1.3.0-rc1.aar` **200**, POM **200** with `<packaging>aar</packaging>`, plus
  sources + javadoc jars and full checksum sets. (A first probe of `…-1.3.0-rc1.jar` returned
  404 — wrong shape, not a missing artifact: this is an Android library and the artifact is
  an **AAR**. Absence needed the explanation; the packaging did.)
- Scarf integration: token auth dead end (401/403/404), correctly parked to the owner's
  dashboard. GPU panel paste validated with one real discrepancy: paste says **ceiling
  1.10 GHz**, lab `sgpu` devfreq max is **900 MHz** (0.90 GHz) — unresolved which is right.

### 2. Social automation — killed, and still off

Owner, 12-16 02:23: *"kill automation"* … *"the automation for scocials"* … *"thanks it was
driving me mad."* The admin agent verified at 08:18: act gate absent → publish paths answer
`POLICY_DENIED`, `/tmp/social_listen.pause` present, services restarted in observe-only, no
boot path re-creates the gate. **Re-verified 2026-12-17:** pause file still present
(`Dec 16 02:26`), act gate still absent.

### 3. rish-mcp → the lab's own relay

Owner pasted the rish-mcp config screen (relay `wss://mcp.turin.my/agent`, token
`123456789`), asked *"woudd that not be good for this lab"* → *"see what you can do about
that."* Result: the loopback relay built and documented (`wiki/RISHMCP-RELAY.md`, watchdog
service 44), owner setup = 30 s of app UI. Pairing link `http://192.168.1.2:4096/auth/connect/…`
seen later in the same session (not resolved here).

### 4. Profile / brand — "fix all"

GitHub page review; X `@DigiDevTeam`; LinkedIn slug flagged broken by the owner. Outcome not
re-verified in this review.

### 5. Smartwatch (window edge)

LinkSmart `MOY-53V3-2.0.0`, MAC `38:3F:50:39:D5:76`, "connected via volcano fit", DaFlasher
route discussed, app "made for an older version of Android" — owner asked to get it working
"using one of our sandbox apps." Most of this ran 12-15 09:15→22:05, i.e. **just outside the
48 h window**; in-window tail is a stale-session scrub. Outcome not re-verified.

### 6. DNS — a misdiagnosis corrected

Owner: *"fix dnw"*. Measured: `getent hosts` resolves, `curl https://example.com` → 200;
**`ping` fails** with `/system/bin/ping: Operation not permitted` — the proot cannot exec
`/system/bin` and the Termux uid lacks `CAP_NET_RAW`. DNS was never broken.

### 7. This android session

Firmware release-history verification (device = newest build `S721BXXSGEZK1`), F-065
correction (GitLab token live again; MEMORY-CORE was still claiming EXPIRED five days after
the wiki said RESOLVED), mirror parity closed by API reads.

### 8. Outreach — started, NOT set up

12-17 20:15 owner: *"help me send some outreach — this week twice a day an interesting
artifact about the lab."* The admin agent began grounding it (act gate absent; social MCP is
queue-based so posts would wait for approval), then the run was **interrupted at 20:19**
(`Step interrupted`), with two text-less turns at 21:59. **Nothing was scheduled or sent.**

### 9. Admin re-tasking — awaiting confirmation

12-17 19:50 owner: *"the lab automation with kazang sinc4 id rather keep my d4vice
exploration. the criteria of the 4 agents be repurpuaed to be responsible to probe."* The
agent read it as: Kazang automation stand down · device exploration prioritised · agent
criteria repurposed around probing — and **asked for confirmation before changing its
operating posture. No answer yet.**

## Cross-cutting findings

1. **Relay volume into the build session is high**: `ses_e11f60ab` received **309 in-house
   relay messages in 48 h** (~1 every 9 min), alternating `forkcheck` and `thermal-alarm`
   ops notices, all flagged "NOT an owner instruction". By design (F-019b), but it dominates
   that session's turn count (309 of its 2013 user turns are this window alone).
2. **Relay retry pattern**: session `ses_d8339d48` ("hello", 3 owner turns, no new content)
   was relayed **6 times between 03:00 and 05:16** by six separate children — repeated
   re-relay of unchanged content.
3. **Credentials in the session log**: the Central Portal token pair (`Bjvo0B` /
   `izHcr…`), the Scarf token (`24NII…`) and GPG passphrase attempts were **pasted into
   chat** and therefore live in `opencode.db` (MASTER_MAP open issue 4 — not scrubbed while
   opencode runs). The PDF on `/sdcard` was deleted; the chat copies remain. Lab policy
   treats keys as disposable, but the Portal token is a **live publishing credential** —
   rotation is a reasonable follow-up after this week's publishing settles.
4. **Battery/thermal**: admin measured 28→37 % charged, then unplugged → 35 % at 41→43.5 °C
   (12-17 15:39). **Now (VERIFIED 22:10Z, `dumpsys battery`): level 78 %, AC charging,
   status 2, temperature 45.8 °C** — charged, but hotter than the 43.5 °C reading.

## Open items

| # | item | state |
|---|---|---|
| 1 | Admin re-tasking (Kazang stand-down, probing criteria) | **PENDING owner confirmation** (19:50) |
| 2 | Outreach campaign (2×/day artifact) | **NOT set up** — interrupted mid-grounding |
| 3 | Central Portal token rotation after publishing | open (chat-log exposure) |
| 4 | CI leg "Verify PureShell (arm64)" failing after 3 m | owner-reported, unverified here |
| 5 | GPU ceiling: paste 1.10 GHz vs lab 0.90 GHz | unresolved |
| 6 | Smartwatch (LinkSmart) app on older-Android | outcome not re-verified (pre-window work) |
| 7 | Battery at 45.8 °C under load | watch; SEVERE thermal seen earlier in the week |

## Evidence tags

- **VERIFIED** (live this review): 50 sessions / 39 relay children / agent split, from
  `session_v2` read-only; PureShell AAR 200 + POM packaging `aar` + sources/javadoc on
  repo1.maven.org; social pause file present and act gate absent; battery 78 % / charging /
  45.8 °C; the legacy `session` table dead (8 rows, max 2026-10-03) while `session_v2` is live.
- **RECORDED** (from session text, not re-executed): Portal "Published" state and deployment
  id; PDF deletion + sweep; GPG key saga; rish relay build; DNS diagnosis; CI failure;
  smartwatch thread; profile fixes; relay message counts into the build session.
- **INCONCLUSIVE**: whether the profile fixes landed (X/LinkedIn/GitHub not re-checked);
  whether the smartwatch thread concluded; GPU ceiling truth.
- **NOT DONE / PENDING**: outreach campaign setup; admin re-tasking confirmation.

## RE-CHECK 2026-12-18 10:1xZ — "1 unpushed commit" and do keys need rotating

**Sync is healthy — no issue, no rotation triggered by it.** The MASTER_MAP diff's
`1 unpushed commit(s) vs gitlab/master` was a snapshot taken inside the 30-min
map_storage_loop's commit→push window. Live API reads minutes later: local = GitHub =
GitLab = `91ff9de2c7ce` (then 91ff9de → 3 auto-commits with parity maintained). Auth
answered: `gh api user` → `digivasserver-ai`; GitLab branch API 200.

**The standing rotation item (open item 3 above) is still real and now measured:**
- Current `central.env` values are in `opencode.db`: `OSSRH_PASSWORD` (33 chars) in 16
  messages, `SIGNING_PASSWORD` (32 chars) in 2 messages, `OSSRH_USERNAME` (6 chars) in 14
  messages — substring counts since 2026-12-14, values not printed.
- Publishing of 1.3.0-rc1 is done, so the "after publishing settles" condition is met.
  **Rotate:** Central Portal token pair → update `/root/.secrets/central.env`.
- **GPG state:** `gpg --list-secret-keys` returns nothing; `/root/.gnupg/private-keys-v1.d`
  is EMPTY (no key material found under /root or /tmp/opencode in a bounded find). So
  `SIGNING_PASSWORD` may be moot unless the 1.3.0-rc1 signing key exists outside this
  proot — UNVERIFIED. If a new key is made for the next release, give it a fresh passphrase.
- **Scarf token**: already a dead end (401/403/404); revoke in its dashboard if active.
- **GitHub PAT / GitLab token**: both live, not in this exposure. Audit remark stands
  (GitHub PAT is admin on 33 repos → narrowing is an owner choice, not a rotation).
