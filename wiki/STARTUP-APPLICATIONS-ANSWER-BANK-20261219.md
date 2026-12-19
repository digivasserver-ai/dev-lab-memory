# Startup/OSS application answer bank + verified program sheet (2026-12-19)

Built at owner request under application pressure ("they throw me off" — the fix is the
bank: every form question maps to a prepared, record-grounded answer). All program
liveness measured 2026-12-19 ~00:25Z from the lab; all traction numbers measured
2026-12-18/19 via `gh api`. **No personal data in this file** — [OWNER] placeholders
only. Rule 13 applies: nothing here names providers, customers or endpoints.

Search-route walls hit while building this (recorded per F-083): `websearch` tool =
HTTP 402 (no credits); library-base `/api/find` (Bing) returned irrelevant results
from this host (Netflix for a Sovereign Tech query) — degraded engine, results
unusable as evidence. Programs below were verified by direct URL checks, not search.

## A. The answer bank (map any form question to these)

| # | question pattern | grounded answer | tag |
|---|---|---|---|
| 1 | What is your project? (one-liner) | "Digivas Connect — AI systems integration, learning and orchestration, across Linux, Windows and Android. The engineering arm ships agent-memory, security-boundary and reproducible-build tooling as both applications and libraries." | RECORDED (identity doc 2026-12-12) |
| 2 | Project type (application/library) | Per artifact: PureShell = application + embeddable SDK (library); durable-sh = library; mcp-audit-toolkit = library/CLI; PROXY-JOURNAL = library; ci-repro = reference configs; the lab itself = system/infrastructure | VERIFIED (repo descriptions) |
| 3 | Functionality | Agent memory with guardrails in code; MCP-server security auditing; signal-resistant shell primitives; reproducible ARM builds; supervised multi-service AI dev lab; security research (Samsung program PoC candidate, unsubmitted) | VERIFIED (docs on record) |
| 4 | Platforms | Linux, Windows, Android — Android is the constraint story and current build host, never the identity headline | RECORDED (owner directive) |
| 5 | Licenses | Apache-2.0 (PureShell, ci-repro), MIT (durable-sh, mcp-audit-toolkit, PROXY-JOURNAL), GPL-3.0 base (Signal, source not public) | VERIFIED (`gh api` licenses) |
| 6 | Team size / structure | "1 — the applicant is the sole core maintainer; day-to-day implementation is also done with AI-agent collaborators under the maintainer's review and evidence gates." | VERIFIED (practice) / owner phrasing |
| 7 | Your role | "Founder and sole core maintainer (applicant)." | RECORDED |
| 8 | Traction / users | HONEST, measured 2026-12-18/19: pureshell 0★ (created 2026-12-13, pushed nightly), durable-sh 1★, mcp-audit-toolkit 1★, PROXY-JOURNAL 1★, ci-repro 0★; public site + 5 engineering write-ups live; no revenue claims. **Never round up, never quote stars as 'users'.** | VERIFIED (`gh api`) |
| 9 | Security training | "No formal external security training or certifications on record. The work is applied security engineering and research, all documented: Samsung Mobile Security Rewards research (criteria mapped, SE/TEE/StrongBox matrix, PoC candidate packaged with the official template — nothing submitted), vendor-advisory mechanism analysis, secure-coding audits, operational security engineering (deny-first gates, evidence gates, secret scanning, credential-incident response)." | VERIFIED (docs) |
| 10 | Security understanding level | Intermediate for young projects (strong practice, no external review yet); Advanced defensible for AI-security work (mcp-audit-toolkit, guardrails-in-code memory layer) — state which the question means | judgment, evidence-tagged |
| 11 | Impact of a security issue | Per project: embeddable SDK flaw = unintended shell path in host apps; library flaw = corruption/failure in integrating scripts; audit-tool flaw = false-negative leaks | RECORDED |
| 12 | Funding to date | "None to date — self-funded." [OWNER confirms] | [OWNER] |
| 13 | How funding helps | External security review of the SDK surface, dependency/secret-scanning hardening, security-regression CI, threat model + SECURITY.md, response capacity; program guidance compounds existing practice | RECORDED |
| 14 | URLs | github.com/digivasserver-ai · digivasserver-ai.github.io · x.com/DigiDevTeam | VERIFIED (site, canonical X per commit 7989fd0) |
| 15 | Country / entity | South Africa — Digivasconnect PTY (LTD) | RECORDED (site footer, identity doc) |
| 16 | Full-time on OSS? | [OWNER — record suggests No, alongside other work] | [OWNER] |
| 17 | GitHub Sponsors? | [OWNER — likely No; confirm] | [OWNER] |
| 18 | Underrepresented in tech? | [OWNER — personal] | [OWNER] |
| 19 | Referred? | "N/A" (no referral on record) | VERIFIED (absence of record) |
| 20 | Why this program | Template: name the program's specific offer (funding, review, credits, guidance) and map it to bank entries 9/11/13 — never generic flattery | — |

## B. Program sheet (5, liveness verified 2026-12-19 ~00:25Z)

| # | program | URL + status | what it is | honest gate vs measured state | triage |
|---|---|---|---|---|---|
| 1 | **GitHub Secure Open Source Fund** | program page fetched OK; official form `forms.office.com/r/YN3MWEKQ5m` (linked from program page; 405-on-HEAD = alive) | funding + security program for OSS maintainers; powered by GitHub Sponsors; year-round; one application keeps future-session eligibility | gate = "active and growing set of users" — measured 0–1★/repo. Apply as future-session registration, not a likely win | **SUBMIT TONIGHT — Q&A fully drafted (this session), zero prep left** |
| 2 | **AWS Activate** | aws.amazon.com/activate/ → 200 | startup credits + support tiers; no equity; application-based | low friction; registered entity (PTY LTD) ✓; traction not required for lower tiers | submit tonight IF credits wanted — browser, Amazon account |
| 3 | **Microsoft for Startups (Founders Hub)** | startups.microsoft.com → 403 from lab host (bot-gated; exists, well-known) | Azure/AI credits + founder benefits for AI startups | AI-systems practice fits the AI-first cohort; details unverifiable from lab — owner checks on the real page | submit tonight IF Azure credits wanted — browser, Microsoft account |
| 4 | **Y Combinator** | ycombinator.com/apply → 200 | equity accelerator, rolling applications, long essay form | brutal odds, months-long process, equity; not a quick funding win | **NOT tonight** — apply only if genuinely pursuing the YC path |
| 5 | **Sloan / OTF (informational)** | sloan.org → 200; otf.net → 200 | Sloan funds OSS via institutions — the accessible Sloan-backed route IS the SOSF (Sloan is a funding partner); OTF = digital-rights tech, application route unverified | no direct individual form on record | informational — no form to submit |

**Dropped, with reasons:** Google for Startups (old URL 404 — moved/retired; current URL
unverifiable from this host: search engines degraded, see header) · Sovereign Tech
Agency (both domains 000 from this host — INCONCLUSIVE, not dead; retry from another
network) · generic "5 forms" padding — refused; an unverifiable form is worse than four.

## C. Rules for any form (the anti-"thrown off" protocol)

1. Map every question to a bank entry; [OWNER] fields get the owner, never a guess.
2. Never fabricate traction, revenue, users or team size — entry 8 is the ceiling of
   what may be claimed, and it is measured.
3. Verify form provenance before typing personal data (check the browser URL against
   the program page's own apply link — the SOSF check that worked tonight).
4. Attestation checkboxes (age, region, attendance, employment) are the owner's alone.
5. Re-measure before submitting: stars, licenses and program status are timestamped
   samples (the lab's standing rule from the CPU-cap lesson).
6. A declined application is data, not failure — SOSF explicitly keeps future-session
   eligibility on one application.