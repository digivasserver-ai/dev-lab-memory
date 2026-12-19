# Why long replies get truncated ("tokenisation / logicat", 2026-12-19)

VERIFIED from the session DB (`session_message`), config and `opencode models`:

- Every assistant message in this session records
  `model: {providerID: opencode, id: deepseek-v4.1-flash-free, variant: "max"}`.
- `variant: "max"` = maximum reasoning effort. Reasoning/thinking tokens are output
  tokens emitted before the visible text or tool-call JSON, so a reasoning-heavy turn can
  spend the whole output budget and end with stop reason `length` - visible text cut, or a
  tool call delivered truncated (`tool.input-incomplete`).
- `1214` in the label is NOT a token count: it is the Cloudflare model-name suffix
  (`cloudflare-ai-gateway/deepseek/deepseek-v4.1-flash-1214` in `opencode models`).
- Nothing in `/root/.config/opencode/opencode.jsonc` sets `variant: max`; it is a
  session/default setting, so it can be lowered.
- The exact numeric output cap is not exposed through the APIs available here
  (`/provider` and `/config/providers` return 404 on 127.0.0.1:49374/49375) - INCONCLUSIVE.

Practical mitigation used in this session: small replies and splitting large file writes
into small appends.
