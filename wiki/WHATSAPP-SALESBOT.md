# WHATSAPP-SALESBOT — autonomous WhatsApp sales bot

**Status: v0 listener LIVE 2026-10-30 (see Build progress).** Scope confirmed by
the user in-session. The design record and build order live here; replies and
the order flow are NOT built yet.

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
| 4 | Watchdog wiring | **wired 2026-10-30** — service #11, pattern `/root/salesbot/salesbot.py`, 11/11 up (VERIFIED) |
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

## Build progress (work log)

**2026-10-30 — v0 skeleton + supervision (VERIFIED).**

- `/root/salesbot/` = `salesbot.py` (+ `config.json`, `salesbot.db` on first
  run). Stdlib-only, my own `/tmp/salesbot.log`, SIG_IGN on signal 36
  in-process (`sig36=ignored` seen at startup).
- `salesbot.py --once` VERIFIED: cursor initialised at bridge rowid **1339**
  — no history replay — and `rows=0` (nothing new at that instant). `--status`
  works (`cursor=… inbound_rows=… pause=…`).
- Schema created ahead of the flow: `meta`, `inbound`, `catalog`, `orders`,
  `order_items`. Cursor lives in `meta` (survives restarts); message row and
  cursor advance in one transaction.
- Watchdog service #11 wired in `loop_watchdog.sh` SVC_TABLE
  (pattern `/root/salesbot/salesbot.py`, launch
  `/root/bin/python3 /root/salesbot/salesbot.py`, 60 s restart gap).
  Watch restarted by explicit PID (no pattern kill), adopted the stale
  pidfile, and brought salesbot up: **`--status` = 11/11 up** (VERIFIED
  2026-10-30T14:52Z).
- Log-only: no `POST /send` anywhere in v0. Nothing has been sent.

**Lesson from the watchdog restart:** relaunching it from python with
`shell=False` turned the documented `>/tmp/...` and `&` into literal argv, so
`setsid` handed the script a bogus argument and the daemon never started —
the stack sat headless for one status gap. The launch line is shell syntax;
run it through a real bash (`setsid setsid nohup ... &`) or with
`shell=True`. Keep this next to trap #7 (never pattern-kill the watchdog/bridge).

**Next steps in the agreed build order:** reply path needs the admin allow-list
number + a user-authorized first send; then catalog admin commands; then the
guided order flow; LLM parser model resolved from MODEL-400 at wiring time.

**2026-10-30 (later) — v1 flow engine, reply path BUILT but GUARDED-OFF
(VERIFIED offline).**

- `salesbot.py` v1 rewritten shaped by `wiki/WHATSAPP-BOT-BENCHMARKS.md`:
  bare-`hi` numbered text menu (digits accepted), guided order flow
  (items → parse → cart → delivery/collection → address → YES-confirm),
  `2) catalog` / `3) my order status` as first-class, admin allow-list with
  `price`/`stock`/`orders`/`pending`, owner-notify on "talk to owner",
  **group chats `@g.us` ignored** (learned from the live traffic being mostly
  a group), chat-state persisted in `chat_state` (restart-safe carts).
- **Outbound gate:** `replies_enabled: false` (config default). Every reply
  is rendered in `/tmp/salesbot.log` as `DRY send` and recorded in the
  `outbound` table with mode=dry — zero real side effects. Bridge `POST
  /send` code path exists and is exercised only when the flag flips true ON
  OWNER INSTRUCTION.
- `--selftest` added: runs the whole flow offline against a throwaway DB —
  **PASS (12 assertions)**: menu, empty catalog, order start, unpriced cart,
  collection, confirm, order #1 saved, status, admin `price`, priced cart
  R750, fulfil, priced order. Group/self messages both filtered.
- Bugs the selftest caught and fixed same-hour: global menu digits (`2`/`3`)
  were eating mid-flow answers (state machine re-ordered: flow answers first,
  global commands only outside a flow); selftest reused the customer JID as
  admin (separated); `fails` list initialised as int; f-string backslash
  (py 3.10 shim) — all fixed and re-passed.
- The real `salesbot.db` migrations: v0-created tables get v1 columns via
  PRAGMA-checked `ALTER TABLE` (`sender`, `fulfil`, `address` on `orders`) +
  new `chat_state`/`outbound` tables.
- Deployment rotated cleanly: daemon SIGTERMed by explicit PID (proc
  cmdline-scan, zero pattern-kill), watchdog relaunched → **11/11 up**, v1
  running, cursor intact at 1339, `replies_enabled=False` (logged at startup).
