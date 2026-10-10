# HuggingFace in this lab — MCP + Inference Providers (owner doc)

**Status: split. Hub/MCP surface VERIFIED working 2026-10-10; Inference Providers BLOCKED (HTTP 402, no credits).**
Probe: `/root/hf_probe.sh` (read-only, never prints the token; re-run it before trusting anything below).

---

## 1. What exists now (VERIFIED 2026-10-10)

| surface | state | evidence |
|---|---|---|
| `HF_TOKEN` | **present**, valid, fineGrained, user **Digivas7** (id `6a5e9c4eb907a2bedc4bb0ca`) | `GET /api/whoami-v2` → 200; token displayName `Tpolg`, `canPay=false`, `isPro=false` |
| token home | `/root/.profile` (`export HF_TOKEN=...`, backup `.profile.bak-20261010-hftoken`) | outside the git repo, so `secret_scan` never sees it |
| `hf-mcp-server` MCP | **WORKING** — `https://huggingface.co/mcp`, Bearer header, 4 tools | `tools/list` → 200 (`hf_whoami`, `hub_repo_search`, `hub_repo_details`, `hf_fs`); 3 live `tools/call`s → 200, no `isError` |
| router catalog | **public, no token** — 126 models | `GET https://router.huggingface.co/v1/models` → 200 with no auth |
| Inference Providers | **BLOCKED** | `/v1/chat/completions` → **402** "You have no remaining credits" for both a plain ping and a `tools`+`tool_choice=required` call |

Config entry: `/root/.config/opencode/opencode.jsonc` (`hf-mcp-server`, `headers: {"Authorization": "Bearer {env:HF_TOKEN}"}`), backup `opencode.jsonc.bak-20261010-hfmcp`. The `?login` query param was **dropped** — with a Bearer header the plain endpoint answers 200; `?login` only exists to start browser OAuth.

**Gotcha that cost a probe:** MCP over this endpoint is *stateful* — `tools/list` without the `mcp-session-id` returned by `initialize` fails with `400 {"error":"Session ID required"}`. Always `initialize` → capture `mcp-session-id` → reuse it. `notifications/initialized` → 202.

## 2. Why the live opencode session showed `anonymous`

`hf_whoami` through the running opencode session returned `status: "anonymous"` even though curl with the same token authenticates. Cause is environmental, not config: the token was appended to `/root/.profile` **after** the opencode server started, and the server process env has `GITLAB_TOKEN` but **not** `HF_TOKEN` (verified from `/proc/<pid>/environ`). Restart opencode from a shell that sources `/root/.profile` and the MCP entry authenticates. The `{env:VAR}` mechanism itself is proven — the `gitlab` entry uses it and works.

## 3. Inference Providers function calling (the guide)

Source: <https://huggingface.co/docs/inference-providers/guides/function-calling> (`huggingface/hub-docs`, `docs/inference-providers/guides/function-calling.md`). **RECORDED — not executable here until credits exist.**

- Auth: HF token; two clients — `huggingface_hub.InferenceClient(token=..., provider="novita")` **or** OpenAI-compatible `OpenAI(base_url="https://router.huggingface.co/v1", api_key=HF_TOKEN)`.
- Tool schema is OpenAI-style JSON Schema (`{"type":"function","function":{name, description, parameters}}`); the model returns `tool_calls`, you execute locally, append `{"role":"tool","tool_call_id":..., "content": json.dumps(result)}`, then make a second call for the final answer.
- `tool_choice`: `auto` / `required` / `{"type":"function","function":{"name":...}}`. The hub client does **not** support the named-function form.
- Strict mode: `"strict": true` + `"additionalProperties": false` → schema-exact arguments (provider support varies).
- Provider pinning: `model="<id>:novita"` suffix (OpenAI client) or `provider=` (hub client); the guide recommends pinning to reduce variance in tool calls.
- Doc caveats worth keeping: models may call functions that don't exist; streaming `delta.tool_calls` arrives in fragments and is not universal.

Lab prerequisites, measured: `huggingface_hub` **installed** in the proot; `openai` and `requests` **missing** (`uv run --with openai` for the OpenAI route).

## 4. What would unblock inference

An account-level action the AI must not take: buy pre-paid credits or subscribe to PRO. Note `canPay=false` on this account — adding a payment method is the prior step. Until then every inference call returns 402 and no amount of script work changes that.

**Free-tier facts, VERIFIED 2026-10-10 via `hf_fs` on `hf://docs/inference-providers/pricing.md`** (the live doc, not recollection):

| Account | Monthly credits | Spendable on | Pay-as-you-go |
|---|---|---|---|
| **Free** | **None** | — | yes, but a credits purchase is required first |
| PRO | $2.00 | all HF compute services | yes |
| Team/Enterprise | $2.00 per seat | all HF compute services | yes |

- PRO credits are general-purpose **compute credits**: Inference Providers, Inference Endpoints, upgraded Spaces/ZeroGPU hardware, Jobs.
- HF charges the provider's own rates with **no markup**; usage breakdown at `huggingface.co/settings/inference-providers/overview`, billing at `/settings/billing`.
- **Custom Provider Key** is the only path that skips HF billing entirely: you register a provider key (Together, Novita, …) in HF settings or in `InferenceClient`, HF still routes the call and swaps the auth, and the provider bills you directly. Code stays unchanged — you still pass the HF token. Included credits do not apply (moot here).
- `hf-inference` (the old "Inference API (serverless)") is billed by compute time × hardware price past your credits, and since July 2025 is mostly CPU work — embeddings, text-ranking, text-classification, small historical LLMs (BERT/GPT-2). It is **not** a free chat route.
- Team/Enterprise can centralise billing with an `X-HF-Bill-To: <org>` header or `bill_to=` client param.

Net for this lab: there is no free chat-inference tier, so a 402 is the expected steady state until the user either subscribes to PRO ($2/mo, which also buys $2 of credits) or wires a custom provider key.

## 5. Reproduce

```bash
/root/hf_probe.sh            # all five checks, ~15 s
/root/hf_probe.sh --mcp      # identity + MCP only
```

Empty or non-200 output is INCONCLUSIVE, never "not supported" — re-run before concluding.
