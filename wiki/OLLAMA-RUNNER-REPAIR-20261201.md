# Ollama runner repair — the local LLM was never actually callable (2026-12-01, FIXED)

## Symptom
The request-router's new `ollama` verb returned, verbatim and honestly:
`error starting llama-server: llama-server binary not found (checked:
/usr/local/lib/ollama/llama-server, … /usr/local/bin/dist/linux-arm64/lib/ollama/…,
/root/dist/…)`. The verb was right; the runner underneath it was broken.

## Cause (VERIFIED, not inferred)
Two Ollama installs coexist on this box:

| install | binary | lib dir | has llama-server? |
|---|---|---|---|
| RPM `ollama-0.40.16-1.1.aarch64` | `/usr/bin/ollama` | `/usr/lib64/ollama` (19 M, armv8 ggml .so's) | **YES** — `/usr/lib64/ollama/llama-server` |
| manual 0.40.19 | `/usr/local/bin/ollama` | `/usr/local/lib/ollama` (886 M) | **NO** — that dir is CUDA v12 + licences only |

`ollama serve` (pid 18559) was running from the **manual** install, whose *compiled-in*
search paths all point at `/usr/local/lib/ollama/...`. The binary it needed was in the
RPM's dir. So the service ran, listened on 127.0.0.1:11434, and correctly reported that
it could not start the inference binary — while a working binary sat one path away.

## Fix (VERIFIED, no restart needed)
`ln -sfn /usr/lib64/ollama/llama-server /usr/local/lib/ollama/llama-server`
Ollama resolves the binary at request time, so the running server picked it up
immediately.

## Verification
| step | evidence |
|---|---|
| direct API before | `{"error":"error starting llama-server: llama-server binary not found …"}` |
| direct API after | `{"model":"qwen3:0.6b","done":true,"prompt_eval_count":13,"total_duration":2543130860}` (2.5 s) |
| via the tool (`router ollama`) | `{"ok":true,"op":"ollama","response":"READY!","model":"qwen3:0.6b"}` |

**Trap found on the way:** `qwen3:0.6b` is a *thinking* model. With `max_tokens: 30` the
verb returned `ok:true` with an **empty** `response` — all the budget went into the
thinking block (`{"thinking":"Okay, the user said …"}`). An empty response here is not a
failure; at 160 tokens it answers normally. Budget for thinking, or use a `/nothink`
prompt.

## Small defect recorded (not fixed)
`router word` for **android** returns `{"ok": false, "primary": "android, humanoid,
mechanical man", "rc": 1, "senses": null}` — a usable answer flagged `ok:false`. The
verb's success test (`bool(senses) or rc == 0`) misses the case where `wn -synsn` exits
1 but the first sense line still parses. Cosmetic but misleading; fix the predicate to
"primary is not None" as well.
