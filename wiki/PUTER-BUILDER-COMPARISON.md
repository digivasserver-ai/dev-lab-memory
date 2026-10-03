# puter-lab vs Puter's AI Builder — function comparison

Private working note, written 2026-10-03. **Nothing here has been sent to Puter or published.**
Method: GitHub API reads of both trees, `package.json`, README, workflows and worker source.
Every figure below came from those files, not from memory.

## The two things

| | `digivasserver-ai/puter-lab` (ours) | `HeyPuter/builder` (theirs) |
|---|---|---|
| created | 2026-09-13 | 2026-09-21 |
| last push | 2026-09-13 | 2026-09-30 |
| stars / forks | 1 / 0 | 195 / 48 |
| language | TypeScript | JavaScript |
| size | 40 KB | 312 tree entries |
| licence | none | Apache-2.0 + THIRD_PARTY_NOTICES.md |

## Function against function

| function | puter-lab | HeyPuter/builder |
|---|---|---|
| purpose | prove Puter.js works end-to-end; CI/CD reference | let a non-coder build an app by describing it |
| audience | developers | prompt-and-get-an-app |
| stack | React 19, TypeScript 5.9, Vite 7, eslint 9 — 14 deps | framework-free vanilla JS, **2 deps** (`@modelcontextprotocol/sdk` 1.30.0, `zod` 4.4.3); devDeps sharp + vite |
| code written by hand | all of it: 5 example components + 1 worker | AI writes it |
| runtime target | Puter-hosted static site + **Puter serverless workers** | browser; generated apps are client-side (jQuery, immediate, jszip, highlight.js in third-party notices) |
| AI | one `aiChat` example | core — 11 specialised builders (app, website, SaaS, deck, form, game, portfolio, landing page, UI, prototype, software) |
| auth / storage / kv | demonstrated through Puter.js: `fileSystem`, `kvStore`, `osInfo`, `uiExamples` | baked into every generated app |
| versioning | git history only | version history, snapshots, drafts, restore |
| testing | none | **65** behavioural test scripts (`scripts/test-*.mjs`) |
| MCP | none | SDK is a **runtime dependency**, not an optional integration |
| output | two live URLs: `lab-react.puter.site`, `lab-hello.puter.work` (`/ping`, `/echo/:msg`, `/health`) | a public URL per project |
| distribution | 2 GitHub Actions workflows → `HeyPuter/puter-worker-deploy-action@v1.0.1` | built in; plus a 53 KB `scripts/build-seo.mjs` and marketing pages aimed at search traffic |
| secrets | `PUTER_AUTH_TOKEN` repo secret | not examined |

## What puter-lab actually proves

Small, but real and non-trivial: React 19 + TypeScript on Puter hosting, a Puter serverless
worker with three routes, and both deployed automatically from GitHub Actions on push. That is the
harder and rarer skill — building and operating on infrastructure you don't own. It also exercises
Puter.js end to end (auth, kv store, filesystem, AI, os info) rather than one narrow API.

## Where it does not stack up

No AI, no versioning, no tests, no MCP, no licence. It is not an AI builder. Describing it as one
in outreach would not survive someone opening the repo for 30 seconds.

## The part that matters commercially

**Puter ships MCP as a core runtime dependency of their builder.** Every app it generates can call
remote MCP servers. That is a distribution channel for MCP servers, and it means a wave of
purpose-built MCP servers will appear attached to those apps.

The audit service already has the proof assets for that wave: three upstream PRs with regression
tests against a live MCP server, the three defect classes (dispatcher drift, platform path drift,
shell-dependency drift), and a public toolkit. Nobody else audited from the client side and shipped
fixes.

## Open question

Whether to approach the Puter team at all is undecided and is the user's call — see the
quiet-path decision in MEMORY.md (2026-10-01: no outbound marketing, nothing sent). Two very
different things could be offered and they should not be conflated:

1. **An audit** of their MCP integration (business development, pricing applies).
2. **The comparison itself** as feedback (a courtesy note, no commercial content).

Nothing will be sent from this lab without explicit instruction.