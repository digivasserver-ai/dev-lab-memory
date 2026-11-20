# Opera MiniPay — wider-range platform mapped (2026-11-20)

**Status: VERIFIED UI capture, observe-only.** Source: `/root/artifacts/minipay/flow_scrape_20261120.jsonl`
(388 events, SHA-256 `a11d2b30e94569aa2d874a27678d78978917c85c2ad6c48c871ccb6a9ecdc39e`).
The user navigated the app; the lab only recorded. No deposit, purchase or withdrawal was submitted
by the lab. Internal only — PII (owner name) and balances appear in the artifact.

## 1. Identity

| item | value | evidence |
|---|---|---|
| App | **Opera MiniPay** — `com.opera.minipay` | VERIFIED (top activity + UI label `MiniPay`) |
| uid | **10381** | VERIFIED (`pm list packages -U`) |
| Network in window | 19 HTTPS connections from uid 10381; Solflare (uid 10406) opened 21 during the handoff | VERIFIED (TCP table) |
| Access gate | biometric / PIN — "Confirm that it's you", "Scan your fingerprint", "Use PIN" | VERIFIED (UI) |
| Currency shown | ZAR in, USDT out | VERIFIED (UI) |

This is the "**another platform allowing a wider range**" the owner opened on 2026-11-20. It is
**not** Spot (`za.co.wigroup.spot.prod`, uid 10483), which was running in the background during
this window but produced no UI or traffic here. Spot remains unmapped.

## 2. Deposit / on-ramp screens (VERIFIED UI)

- **Deposit entry:** `Deposit`, `Directly to USDT or USDC`, `ZAR`, `Bank Transfer`,
  `Debit or Credit Card`, `MoMo`, `View all`, `Wallet or Exchange`.
- **Amount screen:** presets **R400 / R800 / R1 000**, Continue, and **"Minimum amount: R262"**.
- **Transient failure seen:** "Couldn't load recommended offer / Try again" — one offer fetch failed
  and recovered; do not treat as a permanent outage.
- **Payment method selection:** `Bank Transfer`, `Debit or Credit Card`, **`FNB EWallet`**, **`MoMo`**.
  This answers part of the earlier bank question: **FNB eWallet is in scope in MiniPay**.
- **Offer shown:** **1 USDT = 17,54 ZAR**, "You'll get **USDT** with **Cashramp**". That is a live
  displayed offer at that moment — **not a rate to quote to a customer**; rates move and must be
  re-read at the time of sale.
- **Pockets:** "From which pocket?" — pocket named `USDm`, balances `0,02` / `0,06`; wallet view
  showed `$0,08`, `R1,41`, `Deposit`, `Withdraw`, and a promo "Black Friday with 5% cashback".

## 3. The Solflare handoff — new evidence

The screen sequence ended with:

> "Continue in Solflare to complete your payment" · "Open in Solflare" · "Solflare" · **`miniapp.daimo.com`**

`miniapp.daimo.com` is the **only URL captured in any of the five scrapes**. It is a **host**, not a
path — do not invent a route. It identifies the on-ramp miniapp used for the MiniPay → Solflare
leg, which was previously `NEEDS_CONFIRMATION` in the blueprint and money-rails docs.

So the previously unknown leg now has this shape (VERIFIED as a UI handoff, not as an API call):

```
MiniPay (10381) ──▶ miniapp.daimo.com (miniapp) ──▶ Solflare (10406) ──▶ USDT / USDC in pocket
```

Still unknown: the exact fee, the on-ramp's API endpoints, whether 1Voucher is accepted directly
here or only via MoMo/FNB eWallet, and whether the Daimo host is used for all offers or only this one.

## 3b. "Buy Flight Tickets" opens a third-party commerce miniapp (VERIFIED 2026-11-20)

The owner pointed at a **Buy Flight Tickets** tile in MiniPay. `device-control` snapshot (82 nodes)
showed it opens a **Cryptorefills** miniapp — explicit footer: *"Operated by Big Dream Ventures
B.V., Keizersgracht 482, 1017 EG Amsterdam, the Netherlands. KvK 63338149, VAT
NL855193062B01. This app is not operated by Opera or MiniPay."*

**Navigation categories inside the miniapp:** `Flights`, `Stays`, `Gift cards`, `eSIM`,
`Mobile top up`. So the "wider range" the owner mentioned is real: travel, accommodation, gift
cards, eSIM and airtime, paid with crypto.

The screen on capture was the **MTN mobile top-up product** ("MTN Credits mobile_recharge"):
"Top up any MTN prepaid number in South Africa. Pick an amount and the credit either lands on the
number directly or arrives as a recharge PIN by email, usually within minutes, no account or ID
check. **Pay with USDT, USDC or USDm**." Form fields: Amount, Quantity, Estimated price in USDT,
South African phone number, `Add to cart` / `Buy now`, FAQ, 4.28/5 from 7 ratings.

Evidence limits: a tap on `Flights` did not change the snapshot — INCONCLUSIVE (stale 8 s node ref
or a webview hit-target issue), so the **flight search form itself was not mapped**. No amount was
entered, no cart action, no purchase. Fees, settlement times, refund rules and airline/ticket
providers are **UNVERIFIED** — do not promise any of them to a customer. Rule 13: never pitch the
third-party app by name; "we can help with travel" only after the flow is verified.

## 4. Relation to the money rails

The owner's chain was Kazang → MTN MoMo → 1Voucher → Flash / Solflare / bank → cash. MiniPay adds
an alternative **wider-range** on-ramp into Solflare (USDT/USDC) and accepts MoMo, FNB eWallet, bank
transfer and card at the entry point. It does **not** replace Ozow as the preferred Kazang top-up.
See `wiki/MONEY-MOVEMENT-RAILS.md`.

## 5. Rep-facing boundaries

- Never quote the displayed rate or the "5% cashback" promo as a promise — VERIFIED observation at
  one moment, not policy. Never invent a MiniPay fee.
- Rule 13: generic names to customers ("bank transfer", "voucher", "crypto"), never app/provider
  names or hosts like `miniapp.daimo.com`.
- Any deposit still needs a reference where applicable; format remains UNVERIFIED.
- Vend only on a real balance/payment reflection, never on a pending offer.

## 6. Provenance / reproduction

Artifact + hash in the header. uid map: MiniPay 10381 · Solflare 10406 · Spot 10483 · Kazang 10430 ·
Termux 10386. Recorder: `/root/kazang_session_scrape.py` (`--windows` dumps, 600-char log lines,
3 s cycles). Earlier rails notes: `wiki/MONEY-MOVEMENT-RAILS.md`; Flash gaps:
`/root/artifacts/flash/BLUEPRINT-MAPPING.md` §5.
