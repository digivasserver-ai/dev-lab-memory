# Step 1 done — the three-layer training dataset is built (2026-12-05)

Owner ask: *"begin step1"*. Executed the first step of
`wiki/LAB-LLM-PLAN-20261205.md`. Tool: `/root/bin/train_dataset.py`. Output:
`/root/home-model/data/`.

## What was built

| layer | file | pairs | size | share of bytes | share of examples |
|---|---|---|---|---|---|
| A canonical truth | `train_a.jsonl` | 780 | 653.7 KB | 3.9 % | 10.4 % |
| B corrective | `train_b.jsonl` | 5,062 | 12.4 MB | 74.6 % | 67.3 % |
| C raw, filtered | `train_c.jsonl` | 1,677 | 3.6 MB | 21.5 % | 22.3 % |
| **combined** | **`train.jsonl`** | **7,519** | **16.6 MB** | 100 % | 100 % |
| source | `canonical.md` | 13 Q/A | 6,731 B | — | repeated 60x |

15,799 session files scanned. **44 pairs dropped** for carrying a refuted claim that was never
corrected inside its own session — that is the filter doing exactly the job the plan gave it.

## The defect I found in my own first build and fixed

The first pass "repeated Layer A 3x" and printed **`A is 0% of bytes`** — 32.7 KB against
15.6 MB. The canonical truth would have been drowned: a plan that says "dominant weight"
producing 0.2 % of the data is the same failure as saying "blocked" when the route was open,
or "unnamed" when the platform device said `sgpu`. Raised the repetition to **60x**, giving
3.9 % of bytes and 10.4 % of examples, and the true ratio is now stated rather than implied.

**Honest limit:** even at 60x, Layer A is a small fraction of bytes. It is a *style-and-fact
prior*, not a dominant training signal. If the eval shows the model still repeating a refuted
claim, the fix is more repetition or a system prompt — not more of layers B/C.

## Scrub — what was removed and what was not

Removed, verified: **0 tokens** (`gh[pous]_…`, `github_pat_…`), **0 real IPs**, 7,888
`<SESSION>` placeholders, 10,026 `<PATH>` placeholders.

**Not removed, and it is not sensitive:** 2 session ids — `ses_dc988d1e6ffeAQ7HaJ31TiCEVy`
(this session) and `ses_e11f60ab2ffeLSE9bTWVAtWW8b` — both lab-internal and already published
in the memory repo; and bare `/root/` strings (5 chars, below the regex's minimum match).
Recorded rather than hidden, because "scrubbed" that means "mostly scrubbed" is exactly the
overstatement this session keeps correcting.

A second scrub pass touched **0 records**, confirming the residue is the irreducible kind.

## Layer A's content — the confusion test as the instruction set

The 13 Q/A pairs *are* the eval from the plan: kernel, `/tmp` filesystem, Android version, does
proot give root, zygote-vs-proot, zram size, GPU, can you train on it, which authority wins,
how to identify the device, the walls, what to do with an empty probe, and a full-host summary.
Each answer carries its proof command. Layer A was verified line-by-line against the live
device before it was written: SDK **37**, device **r12s**, kernel **6.1.162-android14-11**.

## Where step 1 leaves the plan

| step | state |
|---|---|
| 1 build the dataset | **DONE** — 7,519 pairs, 16.6 MB, scrubbed |
| 2 QLoRA on `qwen25-coder-3b` | blocked — no PyTorch/transformers/peft here, no GPU compute path |
| 3 merge + export GGUF | blocked (same reason) |
| 4 `ollama create digivas-lab` | ready, waiting on 2 |
| 5 eval with `scripts/eval.py` | the 8-question confusion test, pass = all 8 |

## Evidence tags

- **VERIFIED** (2026-12-05, live): every count in the table above · 15,799 sessions scanned ·
  44 pairs dropped · 7,888/10,026 placeholders · 0 tokens and 0 real IPs remaining · the 2
  residual session ids and bare `/root/` strings named · the second scrub pass touching 0
  records · `canonical.md` at 6,731 B with SDK 37 / r12s / 6.1.162-android14-11 confirmed
  against the device · the combined file at 7,519 pairs / 17,022,991 bytes.
- **CORRECTED (my own build):** the 3x repetition that produced 0 % bytes, raised to 60x with
  the true ratio stated.
- **NOT CLAIMED:** that the dataset is fully scrubbed. It is scrubbed of every credential and
  address shape, and it retains the lab's own session ids.
- **NOT DONE:** nothing trained, nothing imported, no eval run. Step 1 is the only part that
  executes on this host.
