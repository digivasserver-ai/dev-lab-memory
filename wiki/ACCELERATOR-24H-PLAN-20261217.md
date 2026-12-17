# 24-hour accelerator application plan (built 2026-12-17 ~22:30Z)

Owner: *"24h application planning — set the needed foundation for application."*
Program: **Google accelerator (name + deadline not yet supplied)** — plan is program-agnostic.
Rule for the whole plan: **nothing goes in the application that a diligence check cannot
reproduce.** Tags VERIFIED / RECORDED / INCONCLUSIVE as everywhere in this lab.

## Objective

In 24 h, produce an application whose every claim resolves to a public, checkable artifact,
and remove the three claims that would fail diligence (patent, posted contributions, revenue).

## The evidence pack (the spine of the application)

| asset | state | link/command |
|---|---|---|
| PureShell on Maven Central | **VERIFIED 2026-12-17** (AAR 200, POM `packaging aar`) | `repo1.maven.org/.../io/github/digivasserver-ai/pureshell/1.3.0-rc1/` |
| License | Apache-2.0, 0 GPL | repo LICENSE + `PURESHELL-SESSION-20261214.md` |
| Docs + site | GitHub Pages live (CI green per session record) | `digivasserver-ai.github.io` |
| Upstream contributions | **0 posted** — 3 drafts queued | `PENDING-CONTRIBUTIONS-QUEUE.md` |
| Patent | **not filed** (enterprise no. ≠ application) | `PURESHELL-SESSION-20261214.md` |
| Revenue | none | `DIGIVAS-DEVELOPER-PORTFOLIO.md` §deliberately-not-claimed |

## Workstreams (ordered by credibility per hour)

**W1 — Post the three upstream PRs (highest value, 4–6 h).**
1. Re-measure each draft first: `proot-distro-567` was **refuted** by live reads (CPU cap
   gone) — rewrite or drop; `gateway-52` and `termux-adb-43` need fresh verification.
2. Fork → branch → push to fork → PR (route proven end-to-end, §FLOW).
3. Definition of done: three PR URLs that resolve, or a documented decision not to post.

**W2 — Pin every link the form will ask for (1 h).**
Maven coordinates + resolve URL · GitHub repo · Pages site · the three PR URLs (after W1) ·
profile README. Verify each returns 200 **at submission time** (links rot; re-check before
submit).

**W3 — Alignment pass on public surfaces (1 h).**
Profile README states contributions as "active scope, queued-unposted" **until W1 lands**;
update only after PRs are real. No patent language on any public page.

**W4 — Draft the answers against the pack (3–4 h).**
Sections: problem (device/systems tooling on-phone), solution (PureShell + methodology),
why now, technical depth (VA_BITS=39, Signal 36, Maven publish — each with its doc),
traction (honest: early open-source, no revenue), team (solo, SA-based), IP (in preparation,
not filed), use of funds/48h plan. Every sentence that can't link to an artifact is cut or
tagged as intent.

**W5 — Demo/reproducibility artifact (2 h, optional).**
One command that reproduces a VERIFIED claim end-to-end (e.g. fetch AAR + checksum, run the
shell's conformance suite) — accelerators value a live demo path over a pitch deck.

**W6 — Review gate (1 h).**
Diligence triage: read every claim as a skeptical reviewer; run the six commands the
application implicitly invites (Maven URL, repo, Pages, PR URLs, license, patent status).
Anything INCONCLUSIVE → reframe, don't assert.

## 24-hour schedule (blocks, not clock times)

| block | work | exit criterion |
|---|---|---|
| H0–1 | W1 triage: re-measure the three drafts | go / rewrite / drop per draft, recorded |
| H1–5 | W1 execution: post PRs | PR URLs resolve (or documented drop) |
| H5–6 | W2 link pack + W3 alignment | every link 200 at that moment |
| H6–10 | W4 draft answers | full draft, every claim linked or tagged |
| H10–12 | W5 demo path (optional) | one command reproduces one VERIFIED claim |
| H12–14 | W6 review gate | zero unlinked assertions in the form |
| H14–24 | buffer: owner review, submit early | submitted, receipt saved |

## Risks and pre-decisions

- **Draft refutation** (`proot-distro-567`): decided — rewrite to "how to measure the cap"
  (a method, not a stale number); the durable lesson from `DRAFT-REFUTED-BEFORE-POSTING`.
- **No program/deadline supplied**: W1–W3 are useful regardless; W4 wording is tuned once the
  program is known (Africa = market/traction lens; AI First = technical depth lens).
- **Time sink risk**: PR review cycles are not in our control — post early, don't block on
  merge; "open PR" is the checkable fact.
- **Rule 13 / PII / spend**: unchanged. No customer names, no credentials, no paid services.

## Definition of done

1. Three PR URLs resolve **or** each has a recorded drop decision.
2. Evidence pack: 6 links, each 200-verified at submission time.
3. Application draft: every factual sentence links to an artifact; patent/revenue/contributions
   stated honestly.
4. Review gate passed; receipt saved to `/root/artifacts/accelerator/`.

## Evidence tags

- **VERIFIED**: Maven AAR/POM live; Apache-2.0/0-GPL; 0 posted PRs in termux org (profile
  audit); patent not filed (lab record); no revenue.
- **RECORDED**: CI green, Pages live, 18/18 conformance (session claims, not re-run here).
- **INCONCLUSIVE**: program name/deadline; whether review cycles allow merges inside 24 h.
