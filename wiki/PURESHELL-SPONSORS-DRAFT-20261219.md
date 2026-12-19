# PureShell GitHub Sponsors offering — DRAFT (2026-12-19, not published)

Status: **DRAFT — awaiting owner decisions.** Nothing here is published: no Sponsors page
exists (the account is not yet a Sponsors account), no SPONSORS.md is committed, and the
landing page is untouched (public surfaces are owner/PR-manager calls, per the standing
rule). This doc carries the drafted offering so the words live in a file, not in chat, and
so the record corrections below are attached to the draft.

## Record corrections to the advice the draft responds to (VERIFIED 2026-12-19)

1. **There is no GitHub org.** `gh api orgs/digivasserver-ai` → 404; the 30 repos resolve
   under `users/digivasserver-ai`. It is a USER account. "Enable Sponsors on the org (not
   personal)" therefore has a prerequisite the advice did not name: accept **personal**
   Sponsors (fastest; Stripe pays a personal bank account — awkward if company receipt is
   the goal), or **create an org first** (the real GitHub-side cost of the company-receipts
   recommendation, plus repo/Pages/Actions migration considerations).
2. **COMMERCIAL.md already exists** in the repo and is more developed than the advice
   assumes: stewardship tiers (Community free / Infrastructure Supporter R120k–R180k/yr /
   Partner R350k–R600k/yr / Anchor R800k–R1.2M/yr), SLA table, "Apache-2.0 forever, no
   dual-license trap", entity **Digivas Connect (Pty) Ltd**. The Sponsors offering must be
   consistent with it: donation tiers ≠ contract retainers; the top Sponsors tier signposts
   to COMMERCIAL.md, it does not replace it.
3. Entity name for copy: **Digivas Connect (Pty) Ltd** (per COMMERCIAL.md's header). CIPC
   registration confirmed to exist in the record (`DIGIVASCONNECT-CIPC-RECORD.md`); the
   registration number is deliberately withheld from the wiki and is not needed on a
   sponsors page. ("AICP" in the source advice is CIPC.)
4. Tax-form detail, lightly flagged (the advice itself defers to the accountant, correctly):
   a South African ENTITY receiving US-source income would typically use **W-8BEN-E** (the
   entity form), not W-8BEN (individual) — the accountant confirms; this is not tax advice.
5. The advice's pitch ("sponsorship funds the verification record") is CONSISTENT with
   COMMERCIAL.md's thesis ("What sponsors fund is the lab infrastructure") — donation-scale
   vs contract-scale versions of the same idea. The draft keeps them explicitly separate.

## The drafted pitch (project voice — evidence-scoped, no overclaim)

> PureShell's code is free forever — Apache-2.0, no dual-license trap, no GPL contamination,
> no root required. Your sponsorship doesn't buy the code; it funds the **record**: the
> four-ABI fingerprint-verified rebuilds, the on-device conformance suites, and the
> provenance documentation that a solo maintainer otherwise absorbs out of pocket. Every
> claim on this project's pages carries a hash, a run, or a tag — that verification overhead
> is exactly what sponsorship buys, and it is auditable: the maintenance cadence is public,
> so donors can see where the money goes.

## The drafted tiers (GitHub Sponsors — donation scale; amounts editable at enablement)

| Tier | Suggested | What it is | What it is NOT |
|---|---|---|---|
| **Supporter** | $5/mo | General support; name in SPONSORS.md (opt-in). Nothing contractual. | No deliverables, no influence. |
| **Sustainer** | $25/mo | Funds the verification cadence the project ALREADY performs per release (rebuilds, on-device suites, provenance record). Makes the existing promises sustainable — it creates no new SLA. | Not a support contract; no priority claims. |
| **Partner signpost** | $100+/mo or contact | A signpost, not a donation-for-services: support/indemnity contracts live in **COMMERCIAL.md** (Digivas Connect (Pty) Ltd retainers, annual, with SLAs). | Donations ≠ services. No "I donated, so I get support" expectation — stated on the page itself. |

Governance line (include on the page): "Sponsorship is a supplement and a signal. It does
not buy roadmap influence, and it is not the project's revenue model."

## The drafted SPONSORS.md (repo root — commit only on greenlight)

```markdown
# Sponsoring PureShell

PureShell is a shell capability for Android — Apache-2.0, free forever, no dual-license
trap. [README](README.md) · [Why PureShell](docs/why-pureshell.md) · [Provenance](provenance/PROVENANCE-SHELL.md)

## What sponsorship funds

Not the code — the **record**. PureShell ships with a verification discipline that is
unusual for a solo project: fingerprint-verified four-ABI rebuilds, 34-case conformance +
29-case differential suites, on-device test runs on real hardware, and a provenance record
where every shipped binary carries its toolchain and hash. That overhead is real work, and
sponsorship is what makes it sustainable. It is also auditable: the cadence is public, so
you can see exactly what your support buys.

## Tiers

- **Supporter** — general support. Nothing contractual; your name here only if you opt in.
- **Sustainer** — funds the verification cadence described above. The project makes no new
  promises at this tier; it keeps the ones it already publishes.
- **Partner signpost** — for support, indemnity, and SLAs, see
  [COMMERCIAL.md](COMMERCIAL.md): commercial stewardship retainers from
  Digivas Connect (Pty) Ltd. Donations and contracts are deliberately separate here:
  sponsoring does not create a support obligation, and a contract is not a donation.

## Entity

PureShell is stewarded by **Digivas Connect (Pty) Ltd** (South Africa). Apache-2.0 §3
includes an explicit patent grant; patent applications are in preparation (not filed).

## Honesty note

Sponsorship is a supplement and a signal — not the project's revenue model, and not a
purchase of roadmap influence. The code stays free either way.
```

(34/34 + 29/29 are the current batch-3 numbers; if a future batch changes them, the gate
moves the docs — the sponsors page quotes the gated numbers, so it cannot drift silently.)

## Owner decisions this draft waits on (checklist, corrected)

1. **Entity + GitHub shape**: personal Sponsors (fastest; personal bank receipt) vs create
   an org (company receipt; migration cost). The company-receipt recommendation implies the
   org route — decide with that cost visible.
2. **Enable Sponsors** (account/org settings; identity + bank + tax form — accountant
   confirms SA treatment of company-received sponsorship: donation vs income).
   **Tax-form detail (RECORDED — owner-pasted Stripe-form advice, 2026-12-19; the
   accountant confirms scope/rates — this lab does not give tax advice):**
   - The ENTITY decision determines the form: company (Digivas Connect (Pty) Ltd) →
     **W-8BEN-E** (foreign entity); personal account → **W-8BEN** (individual). Wrong
     form = delay + incorrect withholding.
   - GitHub Sponsors pays via Stripe (and Stripe for the COMMERCIAL.md contract path
     collects the same docs) — file the form BEFORE the first payout, or the payer
     withholds at the default statutory rate (often 30%).
   - Treaty benefit (the US–SA income tax treaty exists) requires BOTH a valid foreign
     TIN (the SA company tax number) AND the correct treaty article for the income type —
     sponsorship/donation vs service fees vs royalties are different articles; a blank
     TIN with a treaty claim = no benefit. Which article/rate applies: the accountant's
     call, not this record's.
   - Expiry: the form generally lapses after three calendar years (or on change of
     residence) — calendar a resubmission reminder AT FILING TIME (the countdown starts
     then, not now — no lab reminder is warranted before Sponsors is enabled).
   - Permanent address must be a real address, not a PO box (invalidation risk).
   - The SA side is a separate question: how the company treats USD sponsorship/donation
     vs service revenue in SA tax — accountant; both sides matter.
   - ("AICP" in the source advice = CIPC, the SA registry — the record's term.)
3. **Greenlight the files**: commit SPONSORS.md (draft above, ready) + tier descriptions
   into the Sponsors UI.
4. **Landing-page link**: separate owner/PR-manager call (public-voice rules) — the
   standing rule from the vision close-out applies.
5. **Expectations**: first-year Sponsors for a solo dev pre-traction is small (often zero);
   it is a signal and a supplement. The real money paths remain grants (NLnet/OpenSSF-class)
   + commercial support (COMMERCIAL.md). No traction numbers are claimed here — the record
   has none.

## Greenlight path (when decided)

Commit SPONSORS.md to the repo root (body above, numbers re-checked against the gate at
commit time) → fill tiers in the Sponsors UI → landing-page link as a separate one-line
follow-up if the owner wants it. The draft's numbers are the gated ones; the commit step
re-runs the gate so the page cannot ship stale counts.
