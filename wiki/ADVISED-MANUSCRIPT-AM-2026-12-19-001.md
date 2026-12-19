# ADVISED MANUSCRIPT AM-2026-12-19-001 (filled 2026-12-19)

Status: DRAFT. Filled only from the record; blanks stay OPEN, never guessed.

## 0. Document control
Owner (person): OPEN · Owner (entity): Digivas Connect (Pty) Ltd (RECORDED, COMMERCIAL.md)
· Jurisdiction: OPEN · Next review: OPEN

## 1. Project identity (VERIFIED this session unless noted)
| Field | Value | Source |
|---|---|---|
| Project name | PureShell | README |
| Public URL | digivasserver-ai.github.io/pureshell/ | batch-3 record |
| Repo (canonical) | https://github.com/digivasserver-ai/pureshell.git | `git remote -v` |
| Mirrors | GitHub origin; GitLab: OPEN (not recorded for this repo) | |
| Current release | 1.3.0-rc1 | batch-3 record |
| Current batch | batch 3 (2026-12-19) | batch-3 record |
| Shell source size | 2,563 lines / 92,534 B | `wc -lc app/src/main/c/shell.c` |
| Compiled sh (arm64) | 62,328 B | build assets |
| ABIs | arm64-v8a, armeabi-v7a, x86, x86_64 | assets tree |
| Conformance | 34/34 | batch-3 record |
| Differential vs dash | 29/29 | batch-3 record |
| On-device | 14/14 (r12s) | batch-3 record |
| Reproducibility scope | same author/machine, 4-ABI byte-identical; third-party rebuild OUTSTANDING | provenance |
| Known stale artifact | hosted release APK = batch-1 binaries, disclosed at the claim point | live-page fix |

## 2. IP
### 2.1 Copyright
Shell source, PE loader, libptyjni/JNI, harness, provenance tooling, docs, landing page,
name/logo: **owner and assignment status OPEN** - no assignment document is on record.
IP assignment document: OPEN (path: none recorded).

### 2.2 Patent
- Application/grant no.: **none - NOT FILED** (RECORDED: repo states "in preparation (not
  filed; no application number exists)"). `2026/025791/07` is the company's enterprise
  number, NOT a patent application (recorded correction).
- Patent office / title / fees / restoration window / cost: OPEN.
- Decision: OPEN (maintain+pledge / assert / lapse / hold) - needs owner input.

## 3. Licensing
- Core license: Apache-2.0 (VERIFIED: `/root/pureshell/LICENSE`, SPDX line).
- `NOTICE` present. Tier: **Tier 1** (pre-approved).
- LICENSING.md: ABSENT (`ls` this session) - OPEN.
- SUPPORT.md: ABSENT - OPEN.
- SBOM published: OPEN.
- No-rug-pull text: OPEN.
- Trademark policy: OPEN. Governance doc: OPEN.
- Commercial layer: `/root/pureshell/COMMERCIAL.md` (present).

## 4. Commercial model
Entity named for stewardship: Digivas Connect (Pty) Ltd (RECORDED from COMMERCIAL.md).
Model chosen, pricing, SLA, indemnity signer, grants list/status: OPEN.

## 5. Structure
Company registration number / NPO / donation trigger / trademark owner: OPEN.
Traps and sequencing: as in the template, unchanged.

## 6. Sacrifice ledger - all rows OPEN for owner judgement.

## 7. Fork decision
- Stub-DLL slice: OPEN · Wine-as-ELF: OPEN · Windows-on-phone: CLOSED (bootloader/SoC/KVM/root).
- Decision/date: not made.

## 8. Deal readiness
- Reproducible builds: YES (scoped) / third-party OUTSTANDING.
- IP clean+assigned: OPEN · FTO: UNKNOWN · Patent: not filed · License: YES (Apache-2.0).
- Indemnity, bus factor, name ownership, "what is for sale": OPEN.

## 9. Open items
| # | Item | Status |
|---|---|---|
| 1 | IP assignment person -> entity | OPEN |
| 2 | Patent status/restoration | OPEN (not filed) |
| 3 | Patent decision | OPEN |
| 4 | LICENSING.md / SUPPORT.md / COMMERCIAL.md | COMMERCIAL.md present; other two ABSENT |
| 5 | Grant applications | OPEN |
| 6 | Donation trigger | OPEN |
| 7 | `-u` upstream fix | **CLOSED 2026-12-19**: post-sync `merge-lines: 1 remote: gitlab`, parity rc=0 |
| 8 | Third-party rebuild | OUTSTANDING |
| 9 | Nested `$(...)` unterminated edge | OPEN (batch-4 candidate) |

## 10. Verification log (append-only)
| Date | Claim | Tag | Evidence |
|---|---|---|---|
| 2026-12-19 | shell 2,563/92,534; sh 62,328; four ABIs present | VERIFIED | `wc -lc`, assets tree |
| 2026-12-19 | conformance 34/34, differential 29/29, on-device 14/14 | RECORDED | batch-3 note |
| 2026-12-19 | 4-ABI fingerprint proof (same author/machine) | VERIFIED (scoped) | provenance |
| 2026-12-19 | third-party rebuild | INCONCLUSIVE (outstanding) | - |
| 2026-12-19 | `-u` root cause fixed and behaviourally confirmed | VERIFIED | `/tmp/ms_verify_u.log`: rc=0, parity, merge-lines 1, remote gitlab |
| 2026-12-19 | native ARM64 PE runs on-device (shell domain) | VERIFIED | `pe_run=0 exit=42 PASS` |
| 2026-12-19 | app-process exec: file-exec DENIED, anon exec-mmap OPEN | RECORDED | boundary map (JNI, `pe_run=0 exit=42`) |
| 2026-12-19 | patent not filed; 2026/025791/07 = enterprise number | RECORDED | repo/provenance wording |

## 11. Signature / close
Reviewed by: OPEN · Date closed: OPEN
