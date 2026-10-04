# COMMUNITY-FOCUS — this week's agenda

**Directive (user, 2026-10-04):** *"change the agenda. this week we focus on community projects
that could benefit with our knollage base"*.

This **replaces** the MCP-audit revenue focus for this week only. The revenue work is
**paused, not cancelled** — its state is frozen in `GO-TO-MARKET-MCP-AUDIT.md` and it is
resumable. See §5 for exactly what was in flight when the pause happened.

## 1. What "our knowledge base" actually is

`/root/devspace/reports/KNOLLAGE.md` is a **narrow auto-generated probe** (host, Termux
presence, Google auth, repo head). It is not the asset. The real transferable knowledge is
below, and every item is backed by something actually executed in this lab — not reading.

| # | knowledge | hard evidence we own | where |
|---|---|---|---|
| K1 | **MCP server defect classes** — 3 named classes: distribution path drift, tool-dispatch/signature mismatch, external-binary assumptions | 3 upstream PRs, 250-test suite experience, methodology doc | `docs/METHODOLOGY.md` in the public toolkit |
| K2 | **openSUSE/Tumbleweed internals** — zypper.conf under `/etc/zypp/`, RPM macros split across `/usr/lib/rpm/macros*` + `platform/`, aarch64 host-arch detection | PR #1 fixed exactly this on a real box | PR #1 |
| K3 | **uid-2000 Android capability surface** — 551 `com.android.shell` permissions, three-tier model (adb shell / Shizuku+rish / kernel), what genuinely needs root | `shell_caps.sh` audit, verified live | `wiki/ADB-SHELL-CAPABILITIES.md` |
| K4 | **Termux/proot traps** — `pkg` refuses root, no `which`, `find`/`xargs` absent, `app_process` exec = EPERM, `chmod 400` is a no-op on `/sdcard` fuse, SIGINT/signal-36 kills children | each one cost real debugging time | `wiki/REINIT.md` invariants |
| K5 | **Offline JVM/Android builds** — local m2repo, `repo1.maven.org` unreachable, Gradle-plugin/Gradle incompatibility, full APK build with no Gradle at all | `build_apk.sh` + UniHub built and installed | `wiki/REINIT.md` §1–3 |
| K6 | **openSUSE contribution mechanics** — the Membership team has no tooling to verify contributions and asks for a linked evidence list | drafted in their required format | `wiki/OPENCONTRIBUTIONS.md` |
| K7 | **SUSE-ecosystem MCP inventory** — official vs community assets, maturity states | independent third-party inventory | `wiki/OPENSUSE-MCP-LANDSCAPE.md` |

The honest framing: **K1–K2 are cash-carryable and already proven. K3–K5 are the widest
knowledge but the hardest to give away** — they only help a project that already runs on
Android/Termux, which is a small community. Lead with K1–K2.

## 2. Target list, ordered by expected value

### T0 — `HeyPuter/builder`: add the missing CI (user-nominated 2026-10-04)

Full assessment with evidence: **`wiki/HEYPUTER-BUILDER.md`**. Short version:

- Apache-2.0, 217★, created 2026-09-21, **pushed 1 minute before assessment**.
- **`.github/` returns HTTP 404 — there is no CI at all**, while `npm test` chains **65**
  test scripts and `prebuild: npm test` gates every build. So the project enforces its
  suite locally and cannot enforce it on a PR.
- **3 open community PRs**, one a real bug fix (#10), none rejected. The door is open.
- **Their MCP client (`src/mcp/client.mjs`, 331 lines) is genuinely clean.** I read it and
  found no defect worth claiming, so **no MCP-audit PR against them** — overclaiming here
  would cost the credibility the audit service depends on.
- Honest fit: K4/K5 apply (toolchains, CI, offline npm). **K2/K3/K6/K7 do not apply at
  all.** The `opencode` repo topic is positioning, not an integration point — there are no
  agent adapter files in the tree.
- **The real prize is strategic, not technical:** Puter distributes MCP servers, so every
  app their builder makes can call MCP servers. A relationship there is worth more than one
  PR — but the first move is still outward contact, which is a **user gate**.

Blocker to check before starting: **this lab has no Node toolchain**, and
`registry.npmjs.org` is blocked (npmmirror works). Verify we can actually run their suite
before promising a CI PR.

### T1 — Land the three open PRs on `chrisjohntapp/suse-mcp` (highest value, already 90% done)

Verified live 2026-10-04 via the GitHub API — all three `state: open`, `mergeable: true`,
**0 comments, 0 review comments, `updated_at` identical to `created_at`** (i.e. completely
untouched since they were opened):

| PR | title | opened |
|---|---|---|
| #1 | fix: use SUSE paths for zypper.conf and merge the real RPM macro sources | 2026-09-30T22:52:20Z |
| #2 | fix: wire the consolidated tools to their real function signatures | 2026-09-30T22:58:18Z |
| #3 | fix: detect commands with shutil.which instead of the external which binary | 2026-09-30T23:02:05Z |

This is the single best-shaped opportunity in the whole knowledge base:

- The defects are **confirmed real on a live openSUSE machine**, not theoretical.
- Each PR ships **regression tests**, so review is cheap.
- The upstream author has a **fix-it-fast culture already** — PR #1's own description notes
  findings were "reported upstream with fixes and regression tests", which is our work
  coming back to us. The repo is receptive by history.
- **Zero response in 5 days is a signal.** Either the maintainer is inactive or nobody has
  looked. Both are fixable by one polite, specific ping — and that is a **user action**, not
  an AI action.
- The three PRs are **stacked in intent but independent in effect**; #1 and #2 touch
  different modules, so partial landing still yields value.

Honest note on scope: per the 2026-10-01 quiet-path decision, the user chose to send no
follow-up spam. A single factual status ping is not spam; it is different. **Needs the
user's go-ahead.**

### T2 — The unfilled packaging gap (K2 + K7)

`wiki/OPENSUSE-MCP-LANDSCAPE.md` §"Honest observations" #2 already names it: most MCP
servers arrive as `uv`/`npx` invocations from the internet, and **a Tumbleweed-native
`mcp-server-suse` package built and tested in OBS does not exist**. OBS has a karma
mechanism that rewards exactly this.

Why this is unusually well-shaped for us: we already run a patched, 250-test-passing
checkout, so the package has a working upstream to package from. It is checkable, finite,
and it is the kind of contribution that is legible to the Membership team (K6).

### T3 — Publish the fix-it-fast signal (K1)

Observation #4 in the landscape doc: *"A tool that silently reports 'zypper is not
installed' on an openSUSE machine does more damage than a missing tool, because users blame
the distribution."* That sentence describes PR #3 exactly.

The gap is that this work is invisible. `docs/METHODOLOGY.md` and `docs/SAMPLE-AUDIT.md`
exist in the **public toolkit repo** but nothing connects them to a person. The quiet-path
decision removed exactly this linkage on purpose. Reversing that is a **user decision**.

### T4 — Sweep other MCP servers for the same three defect classes (K1)

Our defect classes are general enough to be reusable as a checker. `suse_mcp_check.sh`
already probes an MCP server the way a client does. Extending it from "probe this server" to
"scan this repo for classes 1–3" would let us hand a maintainer a finding instead of a
complaint.

This is the most *repeatable* item and the only one that scales beyond our own PRs. It is
also the one that most needs the agenda decision settled first, because it is open-ended
work with no natural end date.

### T5 — openSUSE registration (K6, previously parked)

Was parked by the old sole-focus directive. Still parked — it needs the user to register,
confirm email, and accept the Guiding Principles. The assets stay ready. Note it is
**sequenced after** T1–T3, because the Membership team asks for a linked evidence list, and
the evidence is stronger once the PRs have landed.

## 3. Sequencing for the week

1. **Unblock T1** — one ping per PR (user action, ~5 min). Then, if a maintainer engages,
   the local branch `local/tumbleweed-fixes` (which merges all three) needs splitting into
   reviewable per-PR form.
2. **Build T2** — the OBS package. Self-contained, finite, no user gate until submission.
3. **Then** choose between T3 and T4 based on appetite.

## 4. What the AI can and cannot do here

| item | AI | user |
|---|---|---|
| T1 ping a maintainer | no | **yes** — outward contact is a user gate |
| T1 split/rebase the branch for review | yes | no |
| T2 build + test the OBS package | yes | no |
| T2 submit to OBS / openSUSE | no | **yes** — needs their account |
| T3 publish anything user-facing | no | **yes** — quiet-path reversal is a user decision |
| T4 build the scanner | yes | no |

## 5. Frozen state of the paused revenue path

Recorded here so the pause costs nothing. From `GO-TO-MARKET-MCP-AUDIT.md`:

- **M1 complete** — CIPC entity confirmed; pricing = adaptable per-deal, Private Offers.
- **M2 complete and published** — `SAMPLE-AUDIT.md` (22-tool matrix, 6 findings),
  `docs/index.html` with GitHub Pages live at
  `https://digivasserver-ai.github.io/mcp-audit-toolkit/`, README service section.
  Toolkit commit `d53d7fd`.
- **M3 partially prepared, zero outreach sent.** Assets exist; the remaining items
  (Partner Center verification, publisher enrollment, sending contacts) are **all user
  gates**.
- Definition of done (first paid invoice, M5 target Nov 30) is **not** abandoned, only
  deferred. The single most useful thing this week is still T1–T2, because landed PRs are
  the evidence that makes the audit service credible.

## 6. Honesty notes

- The PR states above were **read live from the GitHub API in this session**, not recalled.
- `mergeable: true` is GitHub's computed mergeability, not an assurance the maintainer
  agrees with the change.
- "0 comments, untouched" is what the API reports. It does **not** mean the maintainer
  never read them — only that nothing was posted. Do not upgrade this into a claim about
  the maintainer's intent.
- Nothing in §2 has been started. This document is a plan, not a report.
