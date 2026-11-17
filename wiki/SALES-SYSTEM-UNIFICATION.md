# Two sales systems — decision + implementation plan (item 2)

## Current state
| | TUI rep (`ses_e157920e5ffez18XptiQmXZE6Q`) | `salesbot.py` (DRY, `replies_enabled:false`) |
|---|---|---|
| **Authority** | owner-selected, speaks autonomously (rules 11–14) | ledger-only, DRY logs every reply |
| **Fulfilment** | via `/root/bin/kazang` (needs re-auth, item 1) | same CLI, but never enabled |
| **Orders** | recorded in chat history only | `orders` table exists (0 rows) |
| **Outbound guard** | none (relies on human discipline) | single gate `send_text()` (enforced) |
| **Customer context** | full conversation history | cursor + rowid independent of feed |
| **Admin** | owner TUI commands | `admin_jids` (empty), `admin_notify_jid` (empty) |

## Recommendation
**TUI rep = sole customer-facing voice.** `salesbot.py` becomes the **ledger + guard**:
- Rep speaks (WhatsApp inbound → feed → TUI; rep replies via bridge `/send`).
- Every rep order confirmation → `salesbot.py` `INSERT INTO orders` (via a tiny internal API or direct DB write).
- `salesbot.py` keeps the DRY guard (`replies_enabled`) — if ever flipped, it becomes the send gate for both.
- `admin_jids` filled with owner's bare MSISDN → `/cancel`, `/refund`, `/fulfil <id>` commands work.

This matches the owner's 2026-11-17 directive: "you don't have to ask for permission to reply in rep mode, it's a given to make sure you respond" — the rep IS the voice; the ledger is the safety rail.

## Minimal implementation (after Kazang re-auth, item 1)
1. Add a tiny HTTP endpoint on `127.0.0.1:8322` (webhook runner, already supervised) or direct SQLite helper: `POST /log-order {jid, sender, items, total}` → `salesbot.py` inserts row, returns `order_id`.
2. Rep workflow: customer confirms order → rep sends order details to helper → gets `order_id` → tells customer "Order #123 confirmed".
3. `salesbot.py` unchanged except: fill `admin_jids` + `admin_notify_jid` in `config.json` (owner does this once).
4. Fulfillment: rep or admin runs `/root/bin/kazang buy <method> ...` manually (owner-gated spend); updates order `status='fulfilled'` in DB.
5. No more `salesbot.py` polling loop for inbound — the WhatsApp feed already injects into the TUI.

## What owner must decide
- **Confirm**: TUI rep is the single voice; salesbot = ledger/guard.
- **Provide**: bare MSISDN for `admin_jids` (e.g. `2784XXXXXXX`).
- **Confirm**: after Kazang re-auth, first real order is owner-approved (betting rule 14 + owner-gated spend).

Nothing else is needed to unify. The TUI rep already has the voice, the rules, the autonomy, and the bridge. The ledger is the only missing piece.