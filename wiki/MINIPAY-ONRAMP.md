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

The first tap on `Flights` was INCONCLUSIVE (stale 8 s node ref), so a **second, 3-minute capture**
was run with the owner navigating: `/root/artifacts/minipay/flow_scrape_crypto_20261120.jsonl`
(383 events, SHA-256 `1f2cca4fe146590beb9a7639b2f6f56d2a10478460d4beb234b9a62c59bc42ed`,
26 HTTPS connections from MiniPay uid 10381). It completed the mapping:

**Flight search (VERIFIED UI, one sample search):**
- `Book flights with USDT` — "Search hundreds of airlines and pay with USDT, USDC or USDm.
  **Tickets are issued directly by the airline via our IATA-accredited partner.**"
- Form: Origin **Amsterdam Airport Schiphol (AMS)** → Destination **Johannesburg (JNB)**,
  `One way` / `Return trip`, `Only direct flights`, Departure date, `1 x economy`.
- Airport pick-lists included JNB, DUR (King Shaka / Durban), JFK, Burbank (BUR), Columbus
  (CMH), Durango (DRO), Kraków (KRK) — a global catalogue, not SA-only.
- Results: `By South African Airways`, `Direct`, `1h 10m`, departure times 07:30 / 08:40 /
  09:10 / 10:20 / 14:40 / 15:50 / 16:55 / 18:05, "From **252.96**".
- Price breakdown: **Fare 165.84 USDT + Fare taxes 87.13 USDT = 252.96 USDT** for `1 adult`;
  `Baggage` with carry-on `Free` and checked bag; `Confirm and proceed`.

**Gift cards (VERIFIED catalogue):** Roblox (800–10 000 Robux), Amazon.co.za, PlayStation Store,
Steam, Woolworths, Kinguin US, Xbox, Apex Legends for XBOX, Minecraft, Minecraft Minecoins,
NordVPN, NordPass, Netflix, Discord Nitro, Fortnite, Free Fire, Razer Gold USD, IMO Messenger;
displayed ranges `$5 – $1 000`, `ZAR100 – ZAR1,999`, `ZAR150 – ZAR3,500`, `$200`, `$59.99`,
`$1 – $20`, `$1 – $200`, `ZAR250 – ZAR1,000`; some items `Out of stock`. Footer: "Built by
Cryptorefills / Provided under their terms and conditions".

**Other top-ups (VERIFIED):** Mobile top-up spans MTN, **CellC**, **Telkom**, **Lyca mobile**;
data bundles included `500MB Once-off Daily Streaming Bundle` at **1.35 USDT** and `35 MB 1 Month`
at **0.49 USDT**; form requires a South African phone number. FAQ confirms payment with
USDT/USDC/USDm even where the network does not accept crypto directly, with delivery by phone or
email. MiniPay wallet shows `Deposit` / `Withdraw` and a Black Friday 5% cashback promo on the
MiniPay Card.

**Evidence limits:** every price above is a **live observation at one moment**, not a rate to quote
— flight fares and stock are dynamic. **No amount was entered, no cart action, no purchase, no
confirmation.** The literal "cash-out crypto" screen was **not** captured (only the wallet's
`Withdraw` button) — do not claim a specific cash-out rail here; the owner's 10% direct crypto→bank
fee remains a separate RECORDED business rule in `wiki/MONEY-MOVEMENT-RAILS.md`. No URLs appeared in
UI text in this round. Rule 13: never pitch the third-party app by name to a customer; say "let me
confirm" until fees and settlement are verified.

## 3c. Airtime purchase form + Telkom data catalogue (VERIFIED 2026-11-20)

Third 3-minute capture, owner navigating: `/root/artifacts/minipay/flow_scrape_airtime_20261120.jsonl`
(306 events, SHA-256 `ed9b41561d966546b5be0b45db6e02cd04ece041f3431f769f7d543768b8d38e`,
20 connections from MiniPay uid 10381).

**Purchase form (VERIFIED):** `Amount` (R), `Quantity`, `Estimated price` (starts `0.00 USDT`),
`Points you earn`, **`South African phone number to refill`** (pre-filled from the MiniPay profile
— a real number appears in the artifact; **PII, internal only**), `Add to cart` / `Buy now`, and the
guard text `Enter an amount to continue` / `Enter a phone number to continue`. The miniapp also
declares `No permissions requested` — "This mini app doesn't have access to any system permissions
on your phone." No amount was entered, no cart action, no purchase.

**Telkom Mobile data bundles with live USDT prices (VERIFIED display, point-in-time):**
35 MB 1 Month **0.49** · FreeMe 200 MB 7 Days **1.28** · 500 MB Daily Streaming **1.35** ·
2 GB Daily Streaming **3.40** · 500 MB 1 Month **4.61** · Daily Dose 3.5 GB **3.52** ·
All Net 1.5 GB + 1.5 GB **5.70** · Daily Dose 6 GB **6.08** · 3 GB Weekly Streaming **6.72** ·
LTE 10 GB (R149) **9.54** · 5 GB Weekly Streaming **10.11** · Daily Dose 15 GB **11.19** ·
FreeMe 3500 MB 61 Days **12.79** · 10 GB Monthly Streaming **18.81** · 25 GB Monthly Streaming
**23.88** · All Network 20 GB 6 Months **38.32** (all USDT).

**Other VERIFIED UI:** gift-card category showed a **−1%** discount badge alongside the ZAR100–
ZAR1,999 / ZAR150–ZAR3,500 ranges. MiniPay's **Mini Apps** menu lists `Buy CELO`, `Commons`,
`Finance`, `Forti`, `Kiln`, `Rewards`, `Shopping`, `Universal basic income`, `Utility`, and
"Build habits, earn rewards".

**Still not captured:** the **cash-out crypto** screen — only the wallet's `Withdraw` button from
the earlier capture. Do not assert a cash-out rail from this miniapp. All USDT figures above are
displayed observations, **not quotable rates**; stock and pricing are dynamic.

## 3d. Fee rule for crypto purchases (owner 2026-11-20)

**5% fee on crypto purchases of airtime, gift cards and flights** (RECORDED from the owner). This
applies to buying those items with crypto in the wider-range platform; the displayed USDT prices in
§§3b–3c are **before** this fee unless the screen says otherwise — the captures did not show a
fee line, so do not state a rounded total to a customer. Whether this 5% **stacks** with the 5%
1Voucher payment fee or the 10% direct crypto-to-bank payout is **UNVERIFIED** — never quote a
combined figure. The approved customer-facing disclosure is the short line in
`wiki/SALES-REP-FIRST-CONTACT-DIALOG.md`.

## 3e. Funding a flight purchase from the owner's side (RECORDED 2026-11-20)

The owner added that flights on this wider-range platform **can also be paid for by EFT /
bank-transfer or eWallet deposits into MiniPay**, and that **he can transfer USD from his side** to
fund them. So a flight is not
limited to the customer's own crypto balance:

```
customer EFT / eWallet deposit ───────▶ MiniPay wallet ──▶ flight purchase (USDT-priced)
owner USD transfer    ──▶ MiniPay wallet ──▶ flight purchase (USDT-priced)
customer's own crypto ──▶ MiniPay wallet ──▶ flight purchase (USDT-priced)
```

Evidence tags: the **existence** of these two extra funding routes is OWNER-RECORDED. Everything
else is **UNVERIFIED**: the EFT/eWallet bank details and reference format, the USD
transfer rail and address/network, conversion rate and timing, and any fee beyond the recorded 5%
crypto-purchase fee. Do not quote any of those until the owner supplies them. This is **internal
operational knowledge** — never offer to a customer "I'll pay from my side" as a promise; route it
to the Field Manager/owner.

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
