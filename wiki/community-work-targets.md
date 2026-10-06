# Community work that matches your research

Fetched live 2026-10-06. Issue numbers and titles are from the GitHub API on
that date — re-verify before quoting them to a maintainer.

## The shortlist

### 1. MCP conformance suite — the strongest fit available to you

`modelcontextprotocol/conformance` — 129 open issues, pushed daily, and it
ships **`AGENTS.md`, a design guide written for AI agents**. Read
CONTRIBUTING.md and AGENTS.md before touching anything.

Two things make this unusual and worth your time:

- **It institutionalises your exact method.** Its stated purpose is testing MCP
  implementations against the spec, with `requirements/2026-07-28.yaml`
  holding the requirement set. Your method — call every advertised tool, check
  the answer against the spec and against independent ground truth — is what
  this repo is for.
- **It tells agents not to hunt generically.** AGENTS.md: *"Don't point an
  agent at the repo and ask it to 'find bugs.' Generic bug-hunting on a test
  harness produces low-signal PRs."* Instead: pick a specific MUST from the spec
  with no scenario, or take an open issue. That is a gift to you — it tells you
  exactly what a maintainer will accept.

Channel: `#conformance-testing-wg` on the MCP Contributors Discord. Opening an
issue *before* writing code is their stated process, twice.

#### Issues that are your defect classes, already written up

| # | Title | Why it is you |
|---|---|---|
| **516** | Server scenarios fail servers for capabilities they never declared | The suite does not verify a server actually fails a capability it never advertised. This is dispatcher drift as a *missing conformance requirement*. Closest match in the repo to your SUSE finding. |
| **515** | `tools-call-simple-text` passes when the tool does not exist | A check that passes on an absent tool. A false negative in the harness — precisely the failure mode you found when 3 of 22 suse-mcp tools raised `TypeError` on every call while the health check reported green. |
| **505** | `request-state-complete` accepts tool-error results and completions missing documented fields | Same shape: an assertion too weak to fail. |
| **535** | `dns-rebinding-protection`: check Host and Origin validation separately | DNS rebinding is the canonical MCP server vulnerability. Security lane, uncontested. |
| **542** | SEP-1036 (URL elicitation): conformance checks | Elicitation makes the client fetch a server-supplied URL. Auditing that validation is squarely your expertise. |
| **526** | Sessions of failed scenarios are never closed (`close()` skipped on the error path) | A resource leak on an error path. Pure platform/SRE finding. |
| **543** | Traceability refresh workflow stopped opening PRs after #292 merged | Broken CI workflow, zero comments, uncontested. Your `ci-repro` repo is exactly this. |
| **519** | No case sends an empty `x-mcp-header` value | Small, precise coverage gap. Good first PR. |

#### The move that fits your strongest language

`python-sdk` is 24.5k stars. Run the suite against it and report real
conformance failures in Python, where you are strongest:

```sh
node dist/index.js server --url http://localhost:3100/mcp --suite all -o results
```

A genuine conformance failure found by running the suite against python-sdk is
a high-value, low-argument contribution.

#### What will get your PR rejected — know this before you write it

- **Platform path drift and shell dependency drift are not conformance
  violations.** A tool that shells out to a binary which is not installed, or
  hard-codes `/etc/zypper/zypper.conf` where the platform ships
  `/etc/zypp/zypper.conf`, is an *implementation* bug. It belongs in a bug
  report to that server's repo, not in the spec suite. Proposing it as
  conformance will read as not having read the spec.
- One scenario with many checks beats many scenarios with one check (each
  spins its own server, and CI runs the suite against every SDK).
- Every check needs a **negative test** — a deliberately broken implementation
  that makes the check emit `FAILURE`. A passing run proves only that the check
  does not false-positive.
- Severity follows the spec keyword: MUST/MUST NOT → `FAILURE`,
  SHOULD/SHOULD NOT → `WARNING`.
- npm, not pnpm or yarn. Do not commit a second lockfile.

### 2. MCP working groups — standing community work

| Group | Cadence | Fit |
|---|---|---|
| `transports-wg` | **Weekly, Wednesdays 13:00 PST, 60 min. Open attendance, "no approval needed"** | Reliability and error-handling semantics. You have opinions earned from a server that was unreliable on its target platform. |
| `progressive-disclosure-wg` | Repo active, 8 open issues | Tool surface design |
| `agents-wg` | Repo active | Agent behaviour |

A weekly group where attendance needs no approval is the cheapest reputation
compound available. One hour a week, and you are visibly the person who has
actually run servers on a platform where `which` does not exist.

### 3. Work already sitting in your own notes

- **`chrisjohntapp/suse-mcp`** — three PRs open since 2026-09-30, untouched.
  Not nagging; offer the one thing they cannot do themselves: aarch64 openSUSE
  Tumbleweed CI for the suite. They have no environment like yours, which is
  precisely why 253 green tests on your hardware has not moved.
- **`HeyPuter/builder`** — you found 217 stars, Apache-2.0, `npm test` chaining
  65 `node scripts/test-*.mjs` invocations, `prebuild` gated on the suite, and
  **zero CI** (`.github/workflows` 404s). Three community PRs already sit
  unverified. Offering to add the CI is the single highest value-per-hour
  contribution available to you and nobody is competing for it.
- **`mcp-server-suse` for OBS** — roadmap item 2 in your own
  `mcp-audit-toolkit/MAINTENANCE.md`. Packaging gap you identified yourself.

### 4. Adjacent communities, lower priority

- **openSUSE Bugzilla** — triage and verification is genuine contribution and
  it is where your platform-path-drift findings belong upstream. SUSE pays for
  contracts, not per-bug, but the reputation converts.
- **Reproducible builds / aarch64** — your platform is where reproducibility
  defects live. Reproducible-builds.org is a real community with real work.
- **Supply-chain metadata (OpenSSF GUAC, OSV)** — same substance as the
  CodeSupply grant framing in `grants-2026-11.md`. Feed both from one dataset.

## What not to do

Do not mass-report defects across MCP servers. Google suspended its open source
bounty on 2026-10-01 and curl's programme died earlier in 2026, both because
uninvited automated findings overwhelmed small review teams. Get consent, report
one server properly, publish with permission. Your own
`docs/METHODOLOGY.md` already encodes this; the community work is where it pays.