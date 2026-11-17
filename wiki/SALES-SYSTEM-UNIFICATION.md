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

## Payment architecture (owner-confirmed 2026-11-17)
- **Customer pays**: Ozow Instant EFT — strongest payment function, no card details in chat, instant confirmation.
- **We supply**: Kazang VAS (airtime, electricity, vouchers, 1Voucher, betting) — using pre-loaded float.
- **Flow**: order → Ozow payment link → webhook confirms paid → Kazang fulfil → receipt.

Kazang balance (R0.01 now) only needs periodic `loadfunds` from business account, not per-transaction.

## Minimal implementation (after Kazang re-auth, item 1)
1. Add a tiny HTTP endpoint on `127.0.0.1:8322` (webhook runner, already supervised) or direct SQLite helper: `POST /log-order {jid, sender, items, total, payment_ref}` → `salesbot.py` inserts row, returns `order_id`.
2. Rep workflow: customer confirms order → rep sends Ozow payment link → Ozow webhook hits endpoint → `salesbot.py` marks `payment_confirmed` → rep fulfils via `kazang buy` → updates order `status='fulfilled'` → sends receipt.
3. `salesbot.py` unchanged except: fill `admin_jids` + `admin_notify_jid` in `config.json` (owner does this once).
4. No more `salesbot.py` polling loop for inbound — the WhatsApp feed already injects into the TUI.

## What owner must decide
- **Confirm**: TUI rep is the single voice; salesbot = ledger/guard.
- **Provide**: bare MSISDN for `admin_jids` (e.g. `2784XXXXXXX`).
- **Ozow**: merchant credentials + webhook URL (point to `127.0.0.1:8322/ozow-webhook` or similar).
- **Confirm**: after Kazang re-auth + Ozow webhook live, first real order is owner-approved (betting rule 14 + owner-gated spend).

Nothing else is needed to unify. The TUI rep already has the voice, the rules, the autonomy, and the bridge. The ledger + Ozow webhook are the only missing pieces.