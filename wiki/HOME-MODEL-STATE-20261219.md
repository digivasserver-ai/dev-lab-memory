# home-model state (2026-12-19, VERIFIED read-only)

Split build: dataset HERE -> QLoRA on external GPU -> GGUF -> Ollama CPU serve here
(`README.md`, `train_externally.md`, `PLAN-20261205.md`).

| evidence | value |
|---|---|
| data/canonical.md | 7,023 B, 100 lines |
| data/train_a.jsonl (Layer A) | 780 lines / 669,360 B |
| data/train_b.jsonl (Layer B) | 5,468 lines / 13,470,621 B |
| data/train_c.jsonl (Layer C) | 1,717 lines / 3,746,565 B |
| data/train.jsonl (combined) | 7,519 lines / 17,022,556 B |
| data/raw.jsonl, cleaned.jsonl | 297 B each (1 example) |
| models/ | EMPTY - no GGUF, no fine-tuned model |
| eval | questions.jsonl (2 Q), confusion_test.py, results.jsonl; baseline.log 38 B |

Record format is `{instruction, response, layer}` (NOT the `{system,user,assistant}` shape
prepare.py expects - that script only processes raw.jsonl).

## What is not done

- No LoRA was trained and no model was served from this project (nothing listens;
  an earlier wiki claim of "a served 3B model" was corrected - the harness exists, the
  model does not).
- Training here is impossible for measured reasons: no PyTorch/transformers/peft,
  no GPU compute path into the proot, 7.1 GB RAM.

## Possible next steps (not run, owner-gated)

1. Compress/dedupe the 16 MB set - long `[reasoning]` traces dominate the bytes.
2. Keep canonical.md as the high-weight truth layer.
3. Score with eval/confusion_test.py before any external training run.
