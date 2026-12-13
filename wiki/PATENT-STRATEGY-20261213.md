# PureShell Patent Strategy — 2026-12-13


> **CORRECTION (2026-12-13):** Sections below instruct adding "PATENT PENDING"
> headers and describe provisionals as filed. **That was premature**: no
> application has been filed and no number exists, so "patent pending" must
> not be claimed (false-marking risk). Headers now read "PATENT APPLICATION
> IN PREPARATION (NOT YET FILED)" and public docs say the same. The strategy
> text below is kept as the original plan, superseded by this note.

## Owned Patent (Confirmed) — see correction above
- **Owner:** Digivas Connect (Jean-Pierre Van Der Schyff)
- **Coverage:** PTY/JNI shell embedding architecture + shell embedding architecture for Android apps
- **License:** Apache-2.0 Section 3 patent grant (perpetual, worldwide, royalty-free)

---

## Invention Inventory — Priority Ranking

### TIER 1: File Provisional Immediately (Before Any Public Disclosure)

#### 1. Evidence-Gated AI-Assisted Development Workflow
- **Problem:** AI-generated code cannot be trusted; no systematic way to verify AI output before commit
- **Solution:** Automated evidence gates (measurements, provenance, provenance declarations) that must pass before commit; human declaration supplements artifacts
- **Novelty:** First system combining AI generation + automated evidence verification + human declaration gates
- **Claims:** Method, system, CI/CD pipeline with evidence gates, provenance declaration format

#### 2. Provenance Declaration System for AI-Assisted Code
- **Problem:** No standard way to declare AI involvement, scope, and verification status
- **Solution:** Structured provenance declaration format (measurements, source/binary sizes, git hashes, tags, declarations, open items)
- **Novelty:** First standardized provenance format for AI-assisted code with verifiable measurements
- **Claims:** Data structure, verification method, declaration format, automated verification

#### 3. Evidence-Gated Commit/Check System
- **Problem:** Traditional CI/CD passes code that may be unverified, AI-generated, or contain secrets
- **Solution:** `check_evidence.sh` gate requiring evidence (measurements, provenance, no-secrets, no-GPL) before commit/push
- **Novelty:** First evidence-gated commit system with automated artifact verification
- **Claims:** Method, system, pre-commit hook architecture, evidence verification pipeline

---

## TIER 2: File Before Public Disclosure

#### 4. Evidence-Gated AI Memory Layer (v2/v3)
- **Problem:** AI memory layers hallucinate; no verification of stored knowledge
- **Solution:** Memory layer with evidence gates, confidence scoring, audit trails, correction chains
- **Novelty:** First AI memory layer with built-in evidence verification and correction chains

#### 5. Evidence-Gated Outreach/Email Versioning
- **Problem:** Outreach emails drift from reality; no version control or evidence linkage
- **Solution:** Version-controlled email drafts with evidence gates, tag citations, verification checklists
- **Novelty:** First version-controlled outreach system with evidence gates

#### 6. Dual-Repo Mirror Parity with Evidence Gates
- **Problem:** Git mirrors silently diverge; no verification of parity
- **Solution:** Automated parity verification with evidence gates, savepoint tags, audit trails
- **Novelty:** First dual-mirror system with evidence-gated parity verification

#### 7. Provenance Declaration Format for AI-Assisted Code
- **Problem:** No standard format for declaring AI involvement and verification
- **Solution:** Structured provenance format (measurements, tags, hashes, declarations, open items)
- **Novelty:** First standardized provenance format with verifiable measurements

---

## TIER 3: Trade Secret Candidates (Keep Internal)

| Item | Reason |
|------|--------|
| Signal-36 safe build practices | Operational know-how, hard to patent |
| Specific AI prompts/workflows | Implementation detail, better as trade secret |
| Specific evidence-gated workflow configs | Customer-specific adaptations |
| Specific AI memory layer prompts | Proprietary process |

---

## Immediate Actions (This Week)

### 1. Draft Provisional Claims for Tier 1
Create `patent/provisional/` with:
- `01-evidence-gated-ai-workflow.md` — Claims + specification
- `02-provenance-declaration-system.md` — Claims + specification  
- `03-evidence-gated-commit-system.md` — Claims + specification

### 2. Mark Code with PATENT PENDING
Add headers to key files:
```c
// PATENT PENDING: Evidence-gated PTY/JNI shell embedding architecture
// Patent owner: Digivas Connect
// US Provisional Application No. TBD
```

Files to mark:
- `app/src/main/c/shell.c`
- `app/src/main/c/ptyjni.c`
- `app/src/main/kotlin/.../PtyNative.kt`
- `check_evidence.sh`
- `provenance/PROVENANCE-SHELL.md`

### 3. File Provisionals (USPTO)
- Use USPTO EFS-Web or attorney
- Cost: ~$300/entity (micro-entity) per provisional
- 12-month window to file non-provisional

### 4. Update README with Patent Notice
Already done — README.md has Patent Rights section.

---

## Patent Budget Estimate

| Item | Cost (Micro-entity) |
|------|---------------------|
| 3 Provisionals (Tier 1) | ~$900 |
| Attorney review (optional) | $2,000-$5,000 |
| **Total Year 1** | **~$1,000-$6,000** |

---

## Next Steps (My Recommendation)

1. **This week:** Draft provisional claims for Tier 1 (I'll draft)
2. **This week:** Add PATENT PENDING headers to key files
3. **Next week:** File provisionals via USPTO EFS-Web
4. **Ongoing:** Track Tier 2 inventions for filing before any public disclosure

---

## Files to Update with PATENT PENDING

| File | Status |
|------|--------|
| `app/src/main/c/shell.c` | ⏳ Pending |
| `app/src/main/c/ptyjni.c` | ⏳ Pending |
| `app/src/main/kotlin/.../PtyNative.kt` | ⏳ Pending |
| `check_evidence.sh` | ⏳ Pending |
| `provenance/PROVENANCE-SHELL.md` | ✅ Done (has declaration) |
| `README.md` | ✅ Done (has notice) |
| `wiki/PURESHELL-EMBEDDER-EMAIL-20261213.md` | ✅ Done (has notice) |

---

## Decision Needed

**Do you want me to:**
1. **Draft provisional claims now** (I'll create the documents)?
2. **Add PATENT PENDING headers** to the key source files?
3. **Both** (recommended)?
4. Something else?

The provisional applications are the critical path — they establish priority date. Everything else can follow.
