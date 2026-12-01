# AI BUILDS IDENTITY PROFILES — what that maps to in this lab

**Probed 2026-12-01 18:0xZ, read-only.** Owner token: `ai builds identity profiles`.
Interpreted as a topic to map (same shape as the earlier compressed tokens, which got orientation
maps and no writes), **not** as an authorisation to build a profiling system.

Answer up front: **the lab's AI already builds a profile — but an _infrastructure_ profile, not an
identity one. There is no person-profiling anywhere in it, and the reason is a code-level
whitelist, not a convention.** Identity in this lab is *declared*, never *inferred*.

---

## 1. The profile that exists — VERIFIED

Live processes (`loop_watchdog.sh --status`): `ai memory layer v2 up (pid 29023)`, `ai memory v3 up (pid 29241)`.

State files live in `MEMORY_REPO` (`/root/dev-lab-memory`), **not** `/root` — a probe of `/root`
returns ABSENT for all of them, which is INCONCLUSIVE, not zero.

| file | size | rows | note |
|---|---|---|---|
| `observations.jsonl` | 2.9 MB | **17 855** | the profile itself |
| `ai_reasoning.jsonl` | 4.1 MB | **17 385** | chains connecting observations |
| `ai_state_v2.json` | 374 B | — | counters only, no free text |
| `ai_goals.json` | 754 B | — | self-directed goals |
| `corrections.jsonl` | 1.9 KB | **10** | the human-correction channel |

Coverage: **2026-11-09T11:45:03Z → 2026-12-01T18:03:09Z** (22 days continuous).

### What dimensions it actually profiles (17 855 records, counts only)

| category | count | | type | count |
|---|---|---|---|---|
| service | 3 571 | | status | 8 842 |
| mcp | 3 568 | | warning | 6 407 |
| network | 3 530 | | info | 2 320 |
| resource | 2 877 | | milestone | 276 |
| git | 2 320 | | critical | 8 |
| meta | 1 988 | | external | 2 |
| observation | 1 | | | |

Every single record is about **infrastructure**: services up/down, MCP servers, network, disk/CPU
resources, git mirrors, meta-state. **Zero records are about a person.**

Confidence: min 0.80, median 0.95, max 1.00 — and **0 records below `MIN_CONFIDENCE` 0.7**, so the
write gate is genuinely enforced, not decorative.

## 2. Why there is no identity profile — it is the whitelist, not an accident

`ai_memory_layer_v2.py:80` defines the only categories that may ever be written:

```python
SAFE_CATEGORIES = ["resource", "service", "git", "mcp", "network", "meta",
                   "system", "milestone", "status", "warning", "info",
                   "critical", "observation", "pattern"]
```

and line 348 refuses anything else:

```python
if category not in SAFE_CATEGORIES:   # reject, do not write
```

There is **no `person`, `user`, `customer`, `identity`, `demographic` or `behaviour` category**.
So the profiler cannot form an identity observation even if fed one — the schema forbids the class
before any PII regex runs. Layered on top are the decency blocklist and the PII shape checks
(Luhn card/ID, inline credential, bearer/JWT), and refusals are audited as `reason + sha1` only,
never the refused text.

**This is the finding worth keeping: the category whitelist is the identity firewall, and it sits in
the schema rather than in policy prose.** Policy can drift (see DEFECT-40); a whitelist cannot.

## 3. Where "identity" actually lives here — DECLARED, not inferred

The lab does have identity, but it is authored by humans and versioned as docs:

- `wiki/SESSION-REGISTRY.md` — which session id is which role (sales / build / plan / ops / owner).
- `opencode.jsonc` agents — `dev-unlimited`, `sales-rep`, `android`, each with a declared scope.
- `MEMORY-CORE.md` F-001–F-004 — lab identity (host, device `r12s`, transport ≠ identity).

That is **identity-as-contract**: someone wrote it down, and it can be audited. An *inferred*
behavioural profile is a different artefact with different obligations, and this lab has
deliberately not built one.

## 4. FINDING: the AI-memory release gate looks satisfied but probably is not

MEMORY-CORE F-037 records the code release as **HELD by the owner until `corrections.jsonl` has real
entries**, and DEV-PAPERS/AI-MEMORY-LAYER describe the file as `0 rows / does not exist`.

Today it has **10 rows** — which reads like the gate has cleared. It has not been shown to.
All ten share **one timestamp, `2026-11-28T14:17:05Z`**, and identical field lengths
(`reason_len=18`, `corr_len=37`, all with `old_observation`). Ten independent human judgements do not
land in the same second with byte-identical lengths; one loop writing ten rows does exactly that.

So the correct status is **INCONCLUSIVE — looks bulk-seeded, not human-corrected.** This is the same
failure family as the whole MODEL-400 lesson: *a status field is not a measurement.* Do **not** treat
the release as unblocked, and do not flip the HOLD, on the strength of a row count.

**What would settle it:** a correction whose `old_observation` names a specific prior observation, a
`reason` written in the owner's own words, and a timestamp that does not match its neighbours — then
`git log --follow corrections.jsonl` to separate authored entries from a seeding commit.

## 5. The boundary if this was a build request

If "AI builds identity profiles" means **profiles of people** (owner, customers, counterparties),
that collides head-on with standing rules and I would not build it:

- no PII / no customer data is a hard lab rule, not a preference;
- Rule 13 (generic product names) governs anything customer-facing;
- the sales lane has an explicit no-leak boundary (never another customer's details).

What is buildable without touching any of that: **an authored identity profile of the lab itself** —
which is roughly what SESSION-REGISTRY + AGENTS + MEMORY-CORE already are, and could be consolidated
into one signed, versioned artifact. That is a real deliverable; inferring people is not.

## 6. Related
- `wiki/AI-MEMORY-LAYER.md`, `wiki/AI-MEMORY-V3.md` — the layer and the revisit scheduler.
- `MEMORY-CORE.md` F-037 — the HOLD and its (now suspect) release gate.
- `wiki/SESSION-REGISTRY.md` — identity as declared contract.
- `wiki/SCOPE-AND-EVIDENCE-GATES.md` — the deny-first gate pattern the whitelist mirrors.
