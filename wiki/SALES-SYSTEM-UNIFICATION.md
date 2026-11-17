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
## Ozow → Kazang wallet funding method (VERIFIED 2026-11-17)
**Correction to the flow above:** for *funding the wallet*, Kazang handles the paid-confirmation
itself — **no Ozow webhook is needed on our side**. The webhook in the flow above is only for
the *sales ledger* (marking an order paid); the wallet top-up is automatic on Kazang's side.

### What was verified (live backend + jadx of `net.kazang.phoenix`)
- Product: `requestPaymentURL` = **"Ozow Instant EFT"**, category `Load Funds`, `product_id = 20066`.
- Two-call confirm flow, reverse-engineered from `ConfirmationRequest` +
  `RetrofitProductService` (`@POST("{method}Confirm")`) in the Phoenix APK:
  1. `POST /requestPaymentURL` with `product_id=20066`, `msisdn=<client mobile>`,
     `amount=<rands×100>` (backend divides by 100: `5000` → `R50.00`).
     Responds `response_code:0` + `confirmation_number` + "Please confirm to continue".
  2. `POST /requestPaymentURLConfirm` with `product_id=20066`,
     `confirmation_number=<step-1 number>`, `previous_confirmation_number=<same>`.
     Responds `response_code:0` — *"An SMS containing the payment link has been sent to
     <client>. ... Once completed, your account will be topped up automatically."*
- The client opens the SMS link, pays via Instant EFT in their banking app, and **Kazang
  auto-credits the wallet**. We do not build a payment processor or a settlement webhook.
- Detection on our side: poll `kazang session` balance (before/after) — a successful payment
  shows as an increased balance; no push endpoint required.

### CLI wired
`/root/bin/kazang loadfunds [--dry-run] <client_mobile> <amount_rands>` now performs both calls and
prints the confirmation + payment-link SMS result. Backups `kazang.bak-20261117-ozowmsisdn`, `kazang.bak-20261117-dryrun`.
- **`--dry-run` (added + VERIFIED 2026-11-17):** runs STEP 1 only (`requestPaymentURL` → confirmation number,"Please confirm to continue") and returns BEFORE `requestPaymentURLConfirm` — no SMS, no money moved. Safe test: placeholder `0600000000` R50 → HTTP 200, `confirmation_number=147397`, balance stayed `0.01`. Full 2-step send still owner-gated.
- Old CLI was broken: sent `phone` (backend wants `msisdn`) and raw rands (backend wants cents).
- **OUTWARD SIDE-EFFECT:** step 2 SMSes a real payment link to `<client_mobile>`. Owner gate
  before any real number. Test probes used the placeholder `0600000000` (no money moved;
  balance stayed R0.01) — but those probes DID send real SMSes to that placeholder.

### Orchestration (owner's stated intent, 2026-11-17)
"the number would be the clients mobile number and their amount; once they complete the
transaction that should trigger funds added." → implemented as:
`client mobile + amount → loadfunds (2 calls) → SMS link → client pays → wallet auto-topped-up
→ detect balance rise → kazang buy fulfilment → receipt`.

### Still owner-gated
- Real client mobile + amount (SMS is outward + financial — explicit go required).
- Kazang float must be sufficient for fulfilment after top-up; betting rule 14 (18+ /
  responsible gambling / non-refundable) applies to the held R30 order.
- The R30 betting + R4 1Voucher orders remain HELD — no `kazang buy` without explicit owner go.

### Money-send redemption flows — confirmed end-to-end (catalog level)

Both redemption products are present in the live Kazang catalog (`kazang menu`, VERIFIED
2026-11-17, session `91f24cf9-17f3-40a1-9ab5-2ae6a5813344`, balance R0.01):

| product method | display name | category | provider | value |
|---|---|---|---|---|
| `standardBankInstantMoneyRedeem` | Std Bank Money | Money Send | Standard Bank Instant Money | 0.0 (variable) |
| `nedbankCashOut` | Nedbank Cashout | Money Send | Nedbank | 0.0 (variable) |

Both are `cat=Money Send`, `val=0.0` (customer-specified amount), `priv=` (no privilege
restriction). They are invoked via the generic `kazang buy` mechanism:

```
kazang buy <method> mobile=<customer_msisdn> amount=<rands>
```

which POSTs `base_request(session) + {method, mobile, amount}` to
`BASE_URL/<method>`. The backend responds `response_code` (0 = success) and the customer
receives an SMS with the Instant Money voucher / Nedbank cash-out PIN. The Kazang wallet is
debited on success; detect via `kazang session` balance before/after.

**End-to-end flow (each):**
1. `kazang session` — confirm logged in, balance sufficient
2. `kazang buy <method> mobile=<msisdn> amount=<rands>` — POST to method endpoint
3. Backend responds `response_code:0` + confirmation
4. Customer receives SMS with voucher/PIN
5. Wallet debited; verify with `kazang session` balance (decreased by amount)

**Execution constraints:**
- Session must be valid (not response_code 8 expired) — re-auth via `kazang_reauth.sh` if expired
- Balance must cover the amount (currently R0.01 — insufficient for any real redemption)
- Owner go required for every `kazang buy` spend (no money moved without explicit owner approval)
- Test probes use placeholder numbers only; no real client charged

## Nested sales desk cutover + LID→JID delivery fix (VERIFIED 2026-11-17)

### Why
The main OpenCode server (`:49374`) injects the lab's `MEMORY-CORE.md` / `MASTER_MAP.md` /
`STORAGE_MAP.md` and all-allow permissions into every session — a customer-facing rep must
not see lab internals. Separately, replies were going to a **wrong JID**: inbound is
`<LID>@lid` but the bridge wrote `<LID>@s.whatsapp.net`, so `is_from_me:true` was logged
while the customer received nothing (repeated "no responce" complaints).

### What is live
- **Nested server** `:49375` via `/root/sales-desk-serve.sh`. Isolation = `XDG_CONFIG_HOME=/root/sales-home/.config` while data/cache/state stay on `/root`, preserving the credential DB + 721 models. Only 2 config docs load, **0 lab instruction docs**; `cwd=/root/sales-home/desk` so `/root/AGENTS.md` cannot leak. Agent `sales-desk`, model `opencode/nemotron-3.5-lightning-free`. `OPENCODE_CONFIG` alone FAILED (4 docs, lab instructions concatenate) — do not use it.
- **Feed** `/root/whatsapp_feed.py` now takes `--server`/`--mode rep`; live cmd: `/root/bin/python3 /root/whatsapp_feed.py --server http://127.0.0.1:49375 --session ses_e14599f49ffeBjpTdeFcPP0ppr --mode rep`. It resolves LID→MSISDN from `whatsmeow_lid_map` and injects an exact `REPLY-TO-JID` line (`34283234304034@lid` → `27692979929@s.whatsapp.net`); unresolved LIDs fall back to the exact inbound JID.
- **Watchdog** now supervises 21 services (added "nested sales desk", repointed "whatsapp feed"); backup `loop_watchdog.sh.bak-20261117-nestdesk`.

### Evidence (VERIFIED 2026-11-17)
- `:49375 /api/config` → 2 docs, 0 lab-leaking docs; session location `/root/sales-home/desk`.
- Model restated: sells airtime/data/vouchers/bill payment; never says Kazang/Lesaka/Ozow/Spot; only 6 sales docs in context; money/betting/disputes owner-gated.
- Resolver → `27692979929@s.whatsapp.net`; throwaway-session probe (no tools, no sends) made the model return that exact JID, citing `REPLY-TO-JID`; bridge max rowid stayed 2839.
- Cutover: old watchdog chain + old feed stopped; new feed = 1 process; new watchdog pid 7119, `21/21 up, supervision gap: none`, heartbeat OK, one feed / one nested server / one daemon.

### Not yet verified
- **Real customer receipt on the next inbound** — no new inbound after cutover (bridge max rowid 2839). Later check: the next `is_from_me:true` row must carry `chat_jid=27692979929@s.whatsapp.net` and the customer must acknowledge. Until then the fix is VERIFIED at feed/model layer only.
- Confirm whether `27692979929` ("Jean-Pierre", chat "Digivas Development") is the intended real client or an explicit self-test recipient.

### Rollback
Old path kept: main server `:49374`, session `ses_e157920e5ffez18XptiQmXZE6Q`. Restore the two SVC_TABLE lines from the backup and restart the daemon.
