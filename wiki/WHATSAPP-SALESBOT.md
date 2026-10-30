# WHATSAPP-SALESBOT — autonomous WhatsApp sales bot

**Status: CONCEPT 2026-10-30.** Scope confirmed by the user in-session.
Nothing is built yet; this page is the design record and build order.

## Scope (user-confirmed 2026-10-30)

- **Core job: take orders and record them.** The bot talks to customers on the
  WhatsApp Business line, walks an order flow, and stores each order.
- **Autonomy: fully autonomous.** No human-approval gate on replies; orders are
  confirmed by the *customer* typing `confirm` (order integrity, not autonomy).
- **App integrations: pluggable, later.** Decision deliberately deferred; the
  first link is the local order store only (see Open items).

## What this builds on — all VERIFIED, none to re-derive

| piece | fact |
|---|---|
| WhatsApp transport | `whatsapp serve` bridge on 127.0.0.1:8787, Bearer `bridge-token`; owns the **single** companion connection (device 27641725210) |
| inbound read | `GET /messages?after_rowid=N&limit=M` — rowid paging, no replays; `GET /events` SSE is the pushy alternative |
| outbound send | `POST /send` `{"jid": ..., "text": ...}` — persisted to messages.db (`is_from_me`) |
| supervision | services 9+10 of `loop_watchdog.sh`; salesbot becomes service #11 |
| existing inbound AI | `/root/whatsapp_feed.py` injects inbound into an OpenCode session as **untrusted data** with "report, do not auto-reply" |
| LLM assist | free-text terseness needs a model; pick from the verified-working list in `wiki/MODEL-400.md` at wiring time (catalog `active` ≠ entitlement) |

Traps inherited from `wiki/WHATSAPP-CLI.md`: one connection only (use the
bridge, never a second `whatsapp` websocket; `--no-auto-sync` for local reads),
bridge sends are real side effects, never `pkill -f 'whatsapp serve'` by
pattern (kill by explicit PID).

## Architecture v1 — /root/salesbot/

```
        (bridge owns the WhatsApp connection)
whatsapp serve :8787  <--Bearer-->  salesbot.py (supervised, poll by rowid, own cursor)
                                      |      |
                                      |      `-> POST /send  replies/confirmations
                                      `-> salesbot.db (SQLite, local-first)
                                            catalog(item, price, stock)
                                            orders(id, jid, ts, status, total)
                                            order_items(order_id, item, qty, price)
```

- **Polling, not the OpenCode feed.** salesbot reads the local mirror with its
  *own* rowid cursor (persisted in salesbot.db `meta`, survives restarts). It
  and whatsapp_feed.py are independent readers of the same SQLite — no
  StreamReplaced risk; only the bridge holds the websocket.
- **Flow state machine per chat**: greeting/menu → items (free text) → parse →
  cart + total → `confirm` → order recorded + order id sent. State so a
  half-finished cart exits cleanly on restart (v1: in-memory acceptable, note it).
- **Parsing tiers**: v0 deterministic first (integer qty + fuzzy catalog match);
  LLM rewrite only for chat-shaped free text, bounded to order-intent parsing.
- **Admin commands** (allow-list JIDs, everything else is customer flow):
  `price <item> <amount>`, `stock <item> <qty>`, `orders [n]`, `pending`,
  `pause`, `resume`. Admin edits are logged (append-only file + audit intent).
- **Pause/kill switch mirrors the feed's pattern**: `/tmp/salesbot.pause`
  advances the cursor and drops messages (logged), so "stop the bot" never
  rewinds or repeats history on resume.

## Safety rails (fully autonomous ≠ feral)

1. Replies are **reactive only** — no cold messages, no blasts; volume is
   bounded by what customers actually send.
2. Money and stock edits stay admin-only (allow-list JIDs).
3. Unofficial-client ToS risk was accepted when linking (2026-10-29); the bot
   must not increase blast-shaped traffic that would raise ban risk.
4. `master_map.sh` / watchdog status remain the liveness truth
   (`loop_watchdog.sh --status` must show 11/11 after wiring).

## Open items (defaults chosen, user may override)

| # | item | default |
|---|---|---|
| 1 | Admin allow-list number(s) | set from user input on first live test |
| 2 | Initial catalog source | empty; owner populates via admin commands from WhatsApp |
| 3 | Stock semantics | track stock, announce availability only when stock is known |
| 4 | Watchdog wiring | loop_watchdog.sh service #11 (pattern `/root/salesbot/salesbot.py`) |
| 5 | LLM parser model | resolved from MODEL-400 verified list at wiring time |

## Build order (each step runnable + verifiable)

1. v0 skeleton: health-poll the bridge, own cursor, log-only (no sends).
2. Reply path: echo test to the admin's own test chat — **only on explicit
   user instruction** (bridge writes are real side effects).
3. Catalog admin commands, then the guided order flow end-to-end with the
   owner as the customer.
4. Watchdog slot #11 + pause file semantics.
5. LLM parsing tier from MODEL-400 candidates; keep deterministic fallback.
6. THEN reconsider the deferred app links (invoicing, payment status push) on
   top of a working order record.
