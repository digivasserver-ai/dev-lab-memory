# Money-movement rails — Ozow focus + owner-recorded chain (2026-11-20)

**Status: OWNER-RECORDED, not fully verified.** Captured from the owner's 2026-11-20 explanations
after a live R0.01 MoMo transaction was seen in the phone scrape. Tags: **VERIFIED** = observed in
a capture or a tool; **RECORDED** = owner-stated business rule; **INCONCLUSIVE** = not established.
Rule 13: generic product names to customers only — never expose app/provider internals.

---

## 1. Ozow deposit is the rail to focus on

The owner wants **Ozow Instant EFT as the primary inbound rail**, into Kazang as the main account.

| fact | value | evidence |
|---|---|---|
| Kazang load-funds product | **20066** — Ozow Instant EFT (not a vend) | VERIFIED (static RE + CLI) |
| Flow | `POST requestPaymentURL` (mints `confirmation_number`) → `POST requestPaymentURLConfirm` (sends a real SMS link, auto-tops-up on payment) | VERIFIED from RE; step 2 is **owner-gated** |
| Amount | rands × 100 (cents) in the request | VERIFIED (CLI) |
| MCP tool | `kazang_load_funds(phone, amount_rands)` — step 1 always; step 2 needs the owner-gate flag | VERIFIED (live tool) |
| Why primary | Instant EFT from the customer's own bank app, no card; the wallet credit is the trigger to vend | RECORDED (owner) |
| Confirmation | Device-UI / balance only — never claim "settled" from a customer's message | POLICY (existing docs) |
| **Bank compatibility** | **Some banks are NOT compatible with Ozow** — the owner knows this but did not say which | **RECORDED (partial) — UNVERIFIED list** |

**Do not guess the compatible-bank list.** Ozow's own public FAQ (webfetch VERIFIED 2026-11-17,
`wiki/CUSTOMER-LANGUAGE-3-PASSES.md` Pass B) names Capitec, FNB, Standard Bank, ABSA and Nedbank as
supported, but that is the gateway's general list, **not** a verified statement about this specific
integration — and the owner explicitly says some banks fail. Ask the owner for the actual
compatible/incompatible list before quoting a bank to a customer. If a customer names a bank, say
"let me confirm" and escalate.

Known failure vocabulary from that same FAQ (useful for the rep, internal only): "deducted but not
reflecting", "invalid token", "no OTP"; Ozow holds no funds — it is a gateway, so disputes go back
to the bank/merchant.

---

## 2. The chain the owner described (Kazang → cash)

```
Kazang balance ──▶ MTN MoMo ──▶ 1Voucher ──┬──▶ Flash        (3% fee, RECORDED)
                                            ├──▶ Solflare     (crypto; fee exists, amount UNKNOWN)
                                            └──▶ bank app ("spot bank app", name UNVERIFIED) ──▶ cash
```

The owner's exact sequence (RECORDED 2026-11-20): **"from Kazang I can move money to MoMo and MoMo
to 1Voucher and from there into Flash and Solflare and spot bank app into cash."**

- The R0.01 MoMo move observed in round 2 is the owner's demonstration of the **Kazang → MoMo**
  leg. The cash-in UI belongs to `com.momosa` (uid 10036), not Phoenix.
- **1Voucher is the hub**: it feeds Flash, Solflare and the bank/cash leg.
- **Solflare leg now partly evidenced (2026-11-20):** a separate capture of **Opera MiniPay**
  (`com.opera.minipay`, uid 10381) showed the on-ramp handoff
  "Continue in Solflare to complete your payment" → **miniapp.daimo.com** → Solflare (uid 10406).
  MiniPay accepts **MoMo**, **FNB eWallet**, bank transfer and card at entry, with a displayed
  **minimum of R262** and presets R400/R800/R1 000; the offer shown was 1 USDT = 17,54 ZAR via
  Cashramp (a live observation, never a quoted rate). Full detail:
  `wiki/MINIPAY-ONRAMP.md`. The exact on-ramp fee is still **UNKNOWN**.
- "spot bank app" was not expanded — it may be a named banking app or a description of a bank app.
  **UNVERIFIED; ask the owner** before documenting a specific bank.
- Cash-send / Instant Money redeem direction is **UNVERIFIED and conflicting** — the owner says
  redemption **ADDS** to the wallet (a source of payment), while the earlier RE
  (`VAS-APP-PRODUCT-MAP.md`:234, from `SALES-SYSTEM-UNIFICATION.md`) recorded the same functions as
  wallet-**debiting** payouts. **Do not assert either direction** until measured: snapshot
  `kazang session` before and after the first real redemption (baseline captured 2026-11-22:
  `session_uuid 52c00a29-1884-4512-9aff-bdfaf02ff103`, balance R0.00,
  `/root/artifacts/kazang/redeem-direction/`; helper `/root/bin/kazang_balance_snapshot.sh`).
- Kazang remains the **main** account; **Flash is used when needed**; **EFT into Kazang is
  preferred** (owner preference, RECORDED).

## 3. Fees and costs

| leg | fee | evidence |
|---|---|---|
| 1Voucher → Flash deposit | **3%** | RECORDED (owner), not evidenced in app RE |
| 1Voucher → Solflare crypto (buying crypto with 1Voucher) | **5%** | RECORDED / CLARIFIED (owner 2026-11-20: "5% Fee paying with 1Voucher") |
| **Paying with 1Voucher** (any leg, including crypto purchases) | **5%** | RECORDED — the fee attaches to **1Voucher as the payment method**, not to every crypto movement |
| **Crypto purchases — airtime, gift cards, flights** | **5%** | RECORDED (owner 2026-11-20) — the fee applies when crypto is used to buy these items in the wider-range platform (see `wiki/MINIPAY-ONRAMP.md`) |
| **Crypto → bank, direct** | **10%** | RECORDED (owner 2026-11-20) — separate, higher payout fee |
| 1Voucher → bank deposit | **5%** | RECORDED (owner), consistent with the lab's earlier "1Voucher 5%" business rule |
| Kazang → MoMo → 1Voucher | not stated | INCONCLUSIVE |
| Ozow / bank transfer charges | gateway/bank may charge; Ozow itself charges the consumer nothing per its FAQ | RECORDED from public FAQ — re-verify |
| **Immediate payments** | owner does not know if possible or what they cost | **INCONCLUSIVE** — "let me confirm", never promise instant settlement |

## 3b. Crypto rails added by the owner's catalogue update (2026-11-20)

The owner's pasted catalogue adds three crypto movements (verbatim source:
`/root/artifacts/sales/OWNER-CATALOG-20261120.md`):

- **Cash Out Crypto into FNB Ewallet** — crypto → FNB eWallet.
- **Deposit Ewallet into Crypto** — the reverse direction, eWallet → crypto.
- **Buy Crypto with 1Voucher** — the hub's crypto leg, now explicitly listed.
- Crypto bounds changed: **min R270** (was R150), **max R5000** — `R150` is superseded everywhere.
- **Fees (owner 2026-11-20, CLARIFIED): 5% when paying with 1Voucher** (including when buying
  crypto), **10% for a direct crypto → bank payout.** The owner's earlier wording "5% transaction
  fee applied to all crypto transactions" was clarified to "5% Fee paying with 1Voucher" — so do
  **not** apply 5% to crypto movements that are not paid with 1Voucher. Stacking (e.g. 1Voucher 5%
  plus another fee) is **UNVERIFIED** — never quote a combined figure.

Combined with the MiniPay capture (`wiki/MINIPAY-ONRAMP.md`: MoMo / FNB eWallet / bank transfer /
card → USDT via Cashramp, handoff to Solflare through `miniapp.daimo.com`), FNB eWallet is now a
**two-way bridge** between cash and crypto in the owner's model. Exact fees, the on-ramp path and
settlement times are still **UNVERIFIED** — never quote them.

**Flight funding (owner RECORDED 2026-11-20):** a flight on the wider-range platform can also be funded by a **customer EFT / bank-transfer or eWallet deposit into MiniPay** or by an **owner-side USD transfer** — not only the customer's own crypto. EFT/eWallet bank details/reference, USD rail, rate and timing are **UNVERIFIED**; escalate to the Field Manager/owner. Internal only — never promise the customer that we will pay from our side. Detail: `wiki/MINIPAY-ONRAMP.md` §3e.

## 3c. All payment-in methods (mapped 2026-11-21 from the live API)

The welcome lists six, but the Kazang **Load Funds** family holds **13 products / 14 named methods**
— use them when a customer says "my bank isn't on Ozow":

| method | API call | what the customer needs |
|---|---|---|
| Ozow Instant EFT | `requestPaymentURL` → `…Confirm` (product 20066) | an EFT-enabled bank, msisdn, amount; SMS link (owner-gated) |
| Cash deposit — **any retail tile**: Bank Deposit, Boxer, Builders Warehouse, Cambridge, Game, Jumbo, Lewis, Makro, Pick N Pay, Rhino, Shield, Woolworths | `vendorCashDeposit` (**reference, amount, payment_reference**) | deposit at the till **with a reference** — wrong reference = 10% admin fee |
| Cash deposit with fee | `vendorCashDepositWithFee` (reference, amount, fee, payment_reference) | same, fee explicit |
| Cash deposit via QR | `vendorCashDepositQR` (amount, payment_reference) | scan; **no reference field**, so say "keep the reference" |
| EasyPay | `getEasyPayDepositNumber` | kiosk payment of the returned number |
| EFT / eWallet into MiniPay | (separate platform) | owner-held rails; UNVERIFIED |
| 1Voucher | buy → `redeemVoucher` (pin) | 5% fee |
| Crypto | (separate platform) | customer's own USDT/USDC/USDm; 5% on purchases |

Full detail (params per family, both directions) in
`wiki/PRODUCTS-AND-FLOWS-END-TO-END.md` §4. **Cash-out rails require a voucher/PIN** — never collect
those in chat; device UI / owner only.

## 4. Rep-facing rules

1. **Ozow first** for loading the Kazang wallet; bank details for Flash are a fallback when needed.
2. **Never quote a compatible-bank list** until the owner supplies the real one; never invent fees,
   rates or settlement times. Crypto fee is explicitly unknown.
3. **Reference discipline:** direct bank deposits require a reference. The format is **UNVERIFIED**
   — get it from the Field Manager/owner, never invent one. **Owner 2026-11-20: a 10% admin fee
   applies where an incorrect reference is supplied, and providing correct information is the
   customer's responsibility.** This is disclosed in the canonical welcome. Support is offered as
   an option ("leave a message for support and we'll assist") for customers who need help before
   paying — route those messages to the Field Manager/owner.
4. **Trigger to vend is a real balance rise**, not a customer's claim or a pending Ozow link.
5. If asked about instant payments or a bank we have not confirmed: say "let me confirm", escalate.
6. Keep this internal. To a customer: "bank transfer", "voucher", "a small service fee applies" —
   never app names, internal percentages as facts, or lab details.

## 5. Open questions

- Which banks are **incompatible with Ozow**, and which are confirmed working for this integration?
- What exactly is the **"spot bank app"**, and is the bank/cash leg the same as the 5% bank deposit?
- Exact fee for the **1Voucher → Solflare** leg and the on-ramp path (already a known RE gap).
- Whether **immediate payments** exist and what they cost.
- Exact **reference format** for direct deposits, and the four Flash bank account details.
- Whether the 3% / 5% figures are current policy (re-verify before quoting).

## 6. Provenance

Owner statements 2026-11-20 (RECORDED), plus VERIFIED capture evidence in
`/root/artifacts/kazang/REVIEW-ALL-SCRAPES.md` (round 2: MoMo cash-in + R0.01 → R0,00; round 4:
LOAD FUNDS list and ABSA/FNB/Nedbank deposit form) and the already-recorded Ozow RE in
`wiki/BUILD-ORIENTATION-KAZANG.md`, `wiki/BUSINESS-MODEL-RESEARCH.md` §4.2 and
`wiki/CUSTOMER-LANGUAGE-3-PASSES.md` Pass B. No spend was initiated by the lab.
