# BUILD & ROLE BRIEF — consolidated 2026-11-17

One-page catch-up for any model session after restarts. Everything below was
built/VERIFIED today unless tagged RECORDED/POLICY. Detail lives in the linked
wiki docs; this is the index + role.

## Role
- **Default agent**: `dev-unlimited` — autonomous, no clarifying questions, no
  approval waits, edit allowed, evidence-tagged claims (MEMORY-CORE F-038).
- **Selectable agent**: `sales-rep` (`mode: primary`, NOT default) — a trained
  merchandiser/customer-service rep for selling Kazang (Lesaka VAS) over the
  WhatsApp relay, using the ADB-linked `net.kazang.phoenix` app as POS medium.
  Activate ONLY on "sales mode"; exit on "exit sales mode". On activation it
  reads `wiki/SALES-REP-FIELD-GUIDE.md`. Hard rules: STAY ON TOPIC, NEVER LEAK
  data/PII, reply autonomously (no per-message permission), send an ETA ack if a
  reply will take long, spend (`kazang buy/loadfunds`) STILL needs owner go.
  (MEMORY-CORE F-019).
- **Owner's sales tab**: `ses_e88d69861ffemf8YBGFCjApxWN` (agent `sales-rep`).
  WhatsApp 1:1 DMs are relayed there. The lab/dev tab is
  `ses_e171d2f9bffec4oZWU66tQLp5J` (in-house relay target).

## Builds / implementations today
1. **ADB link restored** — paired with owner's 6-digit code, endpoint
   `192.168.1.23:42837`, auto-reconnect + Shizuku up. Runbook `ADB-LINK-VIA-SHELL.md`.
2. **WhatsApp feed** — direct-only (groups muted via `/root/.config/whatsapp-cli/direct-only`),
   pinned to the owner's sales session; watchdog launch command carries `--session`.
3. **SpazaOne RE** — third-party app pulled from phone, full offline triage
   (`SPAZZAONE-RE.md`): Flutter/Firebase, NO embedded AI, bundled Twilio token
   (values at `/root/.config/secrets/`, never in git). Collab brief in private
   repo `digivasserver-ai/3rdparty-sales/docs/COLLAB-BRIEF.md` (commit b2302eb).
4. **Digivas Connect payments blueprint** read (`DIGIVAS-CONNECT-PAYMENTS-BRAND.md`):
   WhatsApp Merchant first, reusable receipt strip — the AI layer is our gap-filler.
5. **aShellYou build** — local 12m36s (5 patches, `ASHELLYOU-PROOT-BUILD.md`) and
   x86-64 GitHub Actions ~7 min (zero patches). Both APKs in `/root/artifacts/aShellYou/`.
   Proved the aarch64-dev bottleneck; CI is the answer.
6. **Watchdog hardened** — duplicate-service detection (log-only), self-match-safe
   `service_running` + `--status`, SVC_TABLE now **20 services**. Daemon restarts
   required after every table edit (in-memory table goes stale).
7. **In-house relay** — local communication layer, no external dependency:
   HTTP inbox `127.0.0.1:8390` + `/root/inhouse-send` + feed injecting into any
   session as marked untrusted data. Supervised services 19-20. Link from OpenCode
   with `/inhouse <text>`. Doc `INHOUSE-RELAY.md`.
8. **Memory/ops** — F-016b mirror parity (verify both remotes end at same commit),
   F-017 map distinctions, F-018 data locations, F-019 sales role; both mirrors
   pushed each sync; parity confirmed repeatedly. Data location rule: durable→repo,
   artifacts→`/root/artifacts/`, secrets→`.config/secrets/`/`.profile`, `/tmp` not storage.

## Current state (last check 18:00Z)
- Watchdog 20/20 up, health OK, daemon 13530; ADB `r12s` uid 2000 boot green;
  WhatsApp bridge connected; in-house relay alive (queue 3); `/inhouse` registered;
  mirrors at parity `dc0592a1d8`; evidence gate clean.

## Honest open items
- No outward contact made to SpazaOne/Digivas (user gate).
- No root performed (locked bootloader, Knox intact) — deliberately not needed.
- WhatsApp group messages stay muted; only 1:1 DMs reach the rep.

## Evidence
- VERIFIED: commands in each linked doc; `loop_watchdog.sh --status/--health`;
  aapt2/apksigner/jadx RE; git parity; config JSONC parse (5 always-on/39 refs).
- POLICY: replies in rep mode are autonomous; no secret values in reports/git.

## Delivery fix 2026-11-17 (why it "didn't land in TUI")
- The brief was posted as a real user prompt into the sales session twice
  (`msg_1eab6b...`, `msg_1eab901...`), but the first attempt failed:
  sales session was on `opencode/deepseek-v4.1-flash-free` and hit
  `provider.free-limit` ("Free usage limit reached"). Root cause of the
  non-delivery was the MODEL, not the relay.
- Fixed by switching the session model via
  `POST /api/session/{id}/model` with body
  `{"model":{"id":"hy4-flash-free","providerID":"opencode"}}` (correct shape —
  `id`, not `modelID`). VERIFIED: session model now hy4-flash-free, outcome
  succeeded after re-delivery.
- In-house feed also retargeted to the sales session (SVC_TABLE + daemon
  restart), so future relay messages land there too. `deliver_brief.py` at
  `/root/deliver_brief.py` is the one-shot helper.
