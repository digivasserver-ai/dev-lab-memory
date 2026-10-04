# GO-TO-MARKET — MCP Audit Revenue (SOLE FOCUS until first paid)

Status: **ACTIVE** (2026-10-02) | Owner: user | Operator: opencode
Supersedes the openSUSE registration task in MEMORY.md — parked, not cancelled.
This is the only agenda item until **money is received**, then until a second sale is repeatable.

## Definition of done

1. **Cash received** from a first paying customer for an MCP server audit (invoice paid, not "listed", not "outreach done").
2. A second paid audit within 45 days of the first, delivered with under one day of bespoke setup.

## The offer

**MCP Server Audit** — fixed scope, fixed price, 5 business days:

| # | check | tool/evidence |
|---|---|---|
| 1 | stdio health probe: every advertised tool is actually callable | `suse_mcp_check.sh` |
| 2 | schema↔signature diff (the "TypeError on every call" class) | static diff method |
| 3 | platform path drift (Fedora paths on SUSE, etc.) | config validation |
| 4 | dependency reality check (tools that shell out to missing binaries) | `shutil.which` class |
| 5 | secret leak scan across git history, DBs, logs, archives | `leak_scan.sh` |
| 6 | deliverable: findings report (PDF) + optional fix PRs with regression tests | template TBD |

Pricing model: **adaptable per deal** (user decision, 2026-10-02).
- Internal floor / public anchor: "from **$250** (pilot) / **$750** per server (standard) / **$2,000** (deep multi-server)"; retainer **$500/mo** only after two audits. Not a fixed price list.
- Microsoft Marketplace: professional services transact via **Private Offers** — custom price and terms per customer, no fixed public price required. Store fee 3% on Microsoft-processed transactions (1.5% on private-offer renewals), listing free.
- Direct/PayPal deals: quoted per scope against the same floor.
- Scope adaptation: the checklist is extensible to Microsoft-stack MCP servers (Azure AI Foundry, Microsoft 365 / Graph, Copilot Studio) so the service fits the Marketplace audience.

## Evidence already in hand (proof assets)

- Public toolkit: github.com/digivasserver-ai/mcp-audit-toolkit (MIT)
- Published methodology: docs/METHODOLOGY.md (three MCP defect classes)
- 3 upstream PRs on `chrisjohntapp/suse-mcp` with fixes + tests
- Real findings from that audit: 3 tools raising TypeError on every call, a `which` dependency absent in the target env, Fedora hard-coded paths on Tumbleweed
- The dev lab itself: 30 repos, working scripts, CI-style probes — evidence of engineering discipline

## Channels (speed order)

1. **Direct + pilot** — personalized outreach to MCP server maintainers and AI dev shops; offer a discounted pilot to one project with public findings. Target 10 personalized contacts/week.
2. **Microsoft Marketplace professional service** (transacted via Private Offers per Microsoft Learn) — parallel while verification completes.
3. **Freelance platforms** (Upwork/Contra) — immediate cash-flow fallback using the same service brief.
4. **Communities** — SA AI/dev groups, MCP developer communities (respect each community's promo rules; no spam).

## Milestones (targets, adjust explicitly rather than drift)

- **M1 — by Oct 5:** entity status confirmed (CIPC business or individual freelancer), pricing chosen, Partner Center verification state known.
- **M2 — by Oct 9:** redacted sample audit report, service brief, landing page on the toolkit repo.
- **M3 — by Oct 12:** Marketplace publisher enrollment + service listing drafted; 20 outreach contacts sent.
- **M4 — by Oct 31:** first signed paid engagement.
- **M5 — by Nov 30:** first payment received. ← definition of done, part 1.

## Blockers to resolve now

- [x] Registered business entity exists (CIPC) — confirmed by user 2026-10-02. Marketplace publisher path open.
- [ ] Partner Center: MAICPP verification status, Publisher Agreement accepted, tax profile (validates before payout), payout profile (PayPal ZA).
- [x] Pricing model set: adaptable per deal (base floor + Private Offers) — user 2026-10-02.
- [ ] First channel decision (recommended: direct pilot now, Marketplace in parallel).

## Kill criteria

If no paid engagement by **2026-12-15**: stop, write up what was tried (response rates, objections), and reassess. Do not keep polishing artifacts.

## Honesty clause

No plan can promise demand. This plan's job is to put a real offer with real proof in front of buyers fast and cheap, and to stop if it does not land.

## Roles

- **AI (opencode):** report template, sample report, service brief, landing/listing copy, outreach research from public data, delivery scripts, tracker upkeep, honest progress reporting.
- **User:** entity/verification decisions, all sign-ups and agreements (the AI never registers or accepts terms on the user's behalf), outreach approval/sending, pricing, invoicing, delivery sign-off.

## Progress log
- 2026-10-04: **PAUSED (not cancelled) by user directive — this week's focus is community projects that benefit from our knowledge base, see `COMMUNITY-FOCUS.md`.** Frozen exactly here: M1 complete, M2 complete and published, M3 prepared with **zero outreach sent**. All three remaining M3 items (Partner Center verification, Marketplace publisher enrollment, sending contacts) are user gates, so nothing AI-doable was being dropped. Definition of done (first paid invoice, M5 target Nov 30) stands and is deferred, not abandoned. Note the overlap rather than the loss: the same defect-class knowledge that makes this service credible is what T1–T2 in `COMMUNITY-FOCUS.md` act on, so the two tracks reinforce rather than compete.

- 2026-10-02: plan created; marketplace mechanics verified (ZA PayPal payout = Yes; listing free; 3% transact fee; professional services sellable via Private Offers; tax profile before payout).
- 2026-10-02: M1 partial — CIPC business entity confirmed by user. Remaining M1: pricing decision, Partner Center verification status check.
- 2026-10-02: M1 pricing gate closed — adaptable per-deal model (Private Offers on Marketplace, floor tiers internal). M2 started: service brief drafted at wiki/gtm/service-brief.md (DRAFT, not published).
- 2026-10-03: **M2 deliverables built and published.** (1) Redacted sample audit report at `mcp-audit-toolkit/docs/SAMPLE-AUDIT.md` — full 22-tool health matrix, 6 findings across the three drift classes, remediation table, 253-passing/1-pre-existing-failure verification; (2) landing page at `docs/index.html`, **GitHub Pages enabled and built: https://digivasserver-ai.github.io/mcp-audit-toolkit/**; (3) README service section added. Toolkit commit `d53d7fd`. Verified clean of credential values and secret shapes before push. Service brief still unpublished pending user approval. Outreach still zero.
- 2026-10-03: M3 partially prepared — the assets M3 needs (landing page, sample report, service brief) now exist, so M3 reduces to outreach contacts + Marketplace publisher enrollment. Partner Center verification status still unknown.
