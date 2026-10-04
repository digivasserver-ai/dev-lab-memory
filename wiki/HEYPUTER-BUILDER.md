# HeyPuter/builder — collaboration assessment

**Assessed 2026-10-04 by live GitHub API + raw file reads.** Every figure below came from
those calls in this session, not from memory. Nothing has been sent to the Puter team.

Verdict up front: **"perfect collaboration" is partly right.** There is one concrete,
genuinely valuable gap that fits our specific skills, and an MCP adjacency worth keeping
open. But most of our knowledge base does not apply to this project, and I found no defect
in their code worth claiming. Details and evidence below so the judgement can be re-checked.

## The project, as measured

| fact | value | source |
|---|---|---|
| repo | `HeyPuter/builder` | API |
| created | 2026-09-21 (2 weeks old) | API |
| last push | **2026-10-04T19:54:42Z** — ~1 min before this assessment | API |
| stars / forks | 217 / 60 | API |
| open issues | **0** | API |
| open PRs | **3**, all from outside the maintainer | API |
| licence | Apache-2.0 | API |
| language / size | JavaScript, 314 tree entries | API |
| author | Nariman Jelveh (HeyPuter) | `package.json` |
| runtime deps | **2** — `@modelcontextprotocol/sdk` 1.30.0, `zod` 4.4.3 | `package.json` |
| devDeps | sharp, vite | `package.json` |
| governance files | **none** — no CONTRIBUTING, no CLA, no SECURITY, no `.github/` at all | tree + API 404s |

The three open PRs, all community:

| PR | title | opened |
|---|---|---|
| #16 | Add regression tests for featured feed sanitization and rendering | 2026-10-03 |
| #12 | Add official project templates | 2026-09-28 |
| #10 | Fix projects disappearing after generation in multiple tabs | 2026-09-26 |

## Where we genuinely fit

### A. There is no CI, and 65 tests that only you can run by hand. ← the real opportunity

Verified: `GET /repos/HeyPuter/builder/contents/.github/workflows` → **HTTP 404**, and
`GET .../contents/.github` → **HTTP 404**. There is no automation of any kind.

Meanwhile `package.json` shows:

- `"test"` = **65 `node scripts/test-*.mjs` invocations chained with `&&`** — so it is
  all-or-nothing: one failure hides the other 64 results.
- `"prebuild": "npm test"` — **every build is gated on the full suite passing.**

So the project has real test discipline, enforces it locally, and has no way to enforce it
on a pull request. All three open PRs — including a bug fix and a regression-test addition —
are sitting unverified for want of a runner.

This maps onto knowledge we actually have (K4/K5): running npm/vite toolchains in
constrained and offline environments, the `registry.npmjs.org` → npmmirror substitution,
`prebuild` recursion traps, and the class of "the suite passes locally but not in CI"
failures. It is a small, self-contained, low-risk contribution that makes every subsequent
PR safer — including ours.

Honest caveat: adding CI is a common offer and this maintainer simply has not taken one.
The reason it is still the best first move is that it is *verifiably* missing and
*verifiably* valuable, not that it is clever.

### B. MCP adjacency — real, but their client is clean

They ship MCP connections as a headline feature (README) and `@modelcontextprotocol/sdk`
is a **runtime** dependency, with a dedicated 331-line client at `src/mcp/client.mjs`,
`src/mcp/network.mjs`, `src/mcp/entry.mjs` and `scripts/test-mcp.mjs`.

I read `client.mjs`. **It is good work, and I am not going to manufacture a finding.** It
already handles: HTTPS-only endpoint validation with no embedded credentials; SHA-256
suffixed tool names to prevent collisions; a 64-tool cap and a 128 KB definition cap;
a pagination cursor loop with an explicit repeated-cursor guard; spec-correct session
termination; detection of the 404-after-session-end case so a dead connection stops
presenting as live; `AbortSignal.any` composition; token zeroing so it is never persisted;
and untrusted-data labelling on both tool results and server-supplied error text. It even
carries a comment describing a defect class it found *itself* (top-level `oneOf`/`anyOf`
in `input_schema` breaking every request) and fixes it in `modelSchema()`.

Two observations, offered as minor and **not** as defects worth a PR:
- `duplicatesStructured()` (line 84) compares `JSON.stringify` output, so it only detects
  the duplicate text block when key order happens to match; otherwise the redundant copy
  is sent anyway. A cost inefficiency, not a correctness bug.
- `modelSchema()` (line 55) uses `properties[name] ??= property`, so when two union
  variants declare the same property name with different types, the first wins silently.
  The server still validates, so the consequence is a slightly wrong advertised schema.

The realistic MCP opening is therefore **not** "audit their client". It is upstream: our
defect classes (K1) describe bugs in MCP *servers*, and their users connect those servers
through this client. Documenting the classes where server authors will meet them is
possible, but it is indirect and it competes with the quiet-path decision.

### C. The door is demonstrably open

Three community PRs, one of them a real bug fix (#10, multiple-tab project loss), none
rejected — they are open, not closed. That is the evidence available about their
willingness to take outside work. It is not evidence they are looking for it.

Apache-2.0 with no CLA is the friendliest possible licence posture for outside
contribution, and the absence of a CONTRIBUTING file means the path is informal and has
to be inferred.

## Where it does not fit — stated plainly

- **K2 (SUSE/zypper internals), K3 (Android uid-2000 capability surface), K6 (openSUSE
  membership mechanics), K7 (SUSE-ecosystem MCP inventory): zero relevance** to a
  browser-based JavaScript app builder. That is four of our seven knowledge areas, and
  they are exactly the ones we spent the most time building. `heyputer/builder` cannot use
  any of it.
- **The `opencode` topic is not a code surface.** The repo topics include `opencode`,
  `claude-code` and `codex`, but the tree contains **no agent/backend adapter files** —
  the only match for those words is `src/content/pages/for-real-estate-agents.js`. Those
  topics are positioning for an AI builder, not an integration point. If the appeal of
  this repo was that it lists `opencode`, that reason does not survive reading the tree.
- **It is not easy pickings.** Two weeks old, 217 stars, pushed one minute before I
  looked. That is a fast-moving project with a high bar and a short attention span.
- **I did not find a defect.** Saying "we found bugs in their MCP client" would be
  inventing a result. It is clean.

## The strongest strategic reason to care

This is the overlap with the paused revenue track, and it is better than the direct
technical fit: **Puter is a distribution channel for MCP servers.** Every app their
builder generates can call remote MCP servers, which means the audit service's future
customers will increasingly be reachable *through* this platform. A working relationship
with a company whose product distributes MCP servers is worth more than one landed PR, and
it is the one thing here that could pull the revenue track forward instead of sideways.

That is still a `hi@puter.com` conversation, which is a **user gate**.

## Recommendation

1. **Open the CI PR (A).** Smallest useful thing, verifiable value, opens the relationship,
   and makes any later PR safer. Pure AI-doable work up to the point of submitting.
2. **Do not lead with an MCP audit claim.** The client is clean; overclaiming here would
   damage the credibility that makes the audit service sellable.
3. **If the user wants the strategic conversation** (Puter as an MCP distribution
   channel, or the audit as a service to them), that is a deliberate outward-contact
   decision reversing the quiet-path stance — theirs to make, not ours.

## Verification notes

- `.github/workflows` → HTTP 404 and `.github` → HTTP 404: two independent API calls, both
  404, not an empty list.
- The 65-test chain and `prebuild: npm test` are quoted from `package.json` fetched from
  `raw.githubusercontent.com` in this session.
- `src/mcp/client.mjs` was read in full (331 lines). The quality assessment above is my
  judgement on code I read, not a verified test result — **I have not run their suite**,
  because this lab has no Node toolchain yet (see §"What would block us").
- Star/fork/issue counts are a snapshot from 2026-10-04 and will be stale quickly.
