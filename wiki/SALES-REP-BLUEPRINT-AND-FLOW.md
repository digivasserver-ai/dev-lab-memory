# Sales Rep — Blueprint & Message Flow (Kazang + Flash + Solflare)

**Built:** 2026-11-20 | **Source:** owner blueprint (2026-11-20) + static RE/mappings (`/root/artifacts/flash/BLUEPRINT-MAPPING.md`, `flash_mcp`/`flash` CLI, Kazang/Flash/Solflare app inventory).  
**Purpose:** encode the full product/service blueprint and the end-to-end customer message flow into the Sales Rep tab so the rep can route, guide, and fulfill consistently. **Internal reference** — Rule 13 applies to all customer-facing output (generic product names only; never expose providers, backends, endpoints, package names, or internals).

**Hard gates (always):** never invent prices/stock/availability — say "let me confirm" and verify via live catalog/app; never ask for PIN/card/CVV/OTP/DOB; never claim payment received or vend on an uncleared balance; never handle credentials/seeds in chat; spend (`kazang buy`/`loadfunds`) is owner-gated/autonomous per current lab policy but only with verified balance and explicit confirmation flow — never guess; on disputes/refunds/credential issues escalate to owner. Fulfilment before awareness: if it cannot be fulfilled now, be honest.

**Current lab state (RECORDED/VERIFIED 2026-11-20):** Kazang CLI/session **NEEDS_AUTH** (expired `response_code 8`, re-auth owner-gated `/root/kazang_reauth.sh`). Flash MCP/CLI **observe-only** (catalog/domains/symbols/endpoints/probe mapped; transact op-level TBD). Solflare + 1Voucher app installed but **not RE-mapped** (UI-drivable via `device-control`, act-gated). Many blueprint items are **MAPPED**; some are **GAP/CONFIRM** until live catalog/in-app verification.

---

## 1. Fulfillment systems (internal routing)

| System | Role | Lab access | Status |
|---|---|---|---|
| Kazang / Phoenix (`net.kazang.phoenix`) | Primary VAS: airtime/data, bill pay, vouchers, gaming, money send/cash-out, bus, load funds | `kazang` CLI / `kazang_mcp`, `device-control` UI | **NEEDS_AUTH** (re-auth owner-gated) |
| Flash Trader (`com.flash.flashtrader`) | Merchant: airtime/data, electricity/water, vouchers (1Voucher/OTT/Flash etc.), transfers (Ria, Mama Money), payments/bill pay, 1Voucher ecosystem/cash-out flows | `flash` CLI / `flash_mcp` (observe-only), `device-control` UI | **PARTIAL MAP** (bundled catalog 2024-11-07; op-level TBD) |
| 1Voucher app (`onevoucher.flash.com.a1voucher`) | 1Voucher wallet/voucher management | `device-control` UI | Installed, not RE-mapped |
| Solflare (`com.solflare.mobile`) | Crypto wallet (SOL/USDT/USDC custody/send/receive) | `device-control` UI | Installed, not RE-mapped |

**Tooling:** `flash catalog/domains/symbols/blueprint`, `kazang session/productMenu/balance` (when live), `device-control` for UI flows.

---

## 2. Full blueprint catalog (owner-defined, 2026-11-20)

Legend: **MAPPED** = evidenced in catalog/RE/docs · **AVAILABLE** = present but op not wired · **NEEDS_AUTH/LIVE** = needs valid session/login/live catalog · **GAP/CONFIRM** = not in current mappings or flow needs confirmation · **LIKELY** = strong signal but unconfirmed path.

### 2.1 Airtime & Data
| Item | Kazang | Flash | Status / notes |
|---|---|---|---|
| Airtime (PIN voucher) | MAPPED (networks/bundles; productMenu→executeProduct) | MAPPED catalog: Airtime (Top Up, eeziAirtime, Voucher) | Confirm network + amount; NEEDS_AUTH/LIVE for exact product/pricing |
| Airtime (direct/pinless) | MAPPED (amount-entry) | AVAILABLE (op TBD) | Confirm network, number, amount |
| Data bundles | MAPPED (voucher/direct/Wi-Fi) | MAPPED catalog: Data (Voucher, Top Up), Global Data | Confirm network + bundle/amount |

**Customer-facing family:** "Airtime & Data"

### 2.2 Bill payments & utilities
| Item | Kazang | Flash | Status / notes |
|---|---|---|---|
| Pay bills via Pay@ (e.g. Fone Yam) | MAPPED (Pay@ family) | MAPPED catalog: `Payments/Pay@` | Need biller/ref/account + amount as required |
| DStv payments | MAPPED (DStv category) | MAPPED catalog: `Payments/DStv` | Need account/smartcard ref |
| Electricity | MAPPED (prepaid/meter) | MAPPED catalog: `Electricity & Water` (Prepaid, Eskom Key Change/Blind Vend, eeziPower, Free Basic, Meter Look Up, Prepaid Water, Global Electricity) | Need meter/account number + amount; token vend |
| Bus tickets | MAPPED (Bus Travel Booking) | GAP/CONFIRM in bundled snapshot | Kazang primary; confirm route/date/details |

**Customer-facing families:** "Pay bills via Pay@" / "DStv payments" / "Electricity" / "Bus tickets"

### 2.3 Vouchers (sell/issue)
| Item | Kazang | Flash | Status / notes |
|---|---|---|---|
| OTT voucher | MAPPED (denoms incl. Any Amount, R5–R1000 per wiki) | MAPPED catalog: `Vouchers/OTT` | Strong in both |
| 1Voucher | MAPPED | MAPPED catalog: category `1Voucher` + partner uses (Betway, Hollywood Bets, Supabets, Intercape, Ikeja, Lift, Talk360, Deriv, Discovery, Tab etc.); `Vouchers/1Voucher`, `Flash/Flash Voucher`; 1Voucher app installed | Core rail; also used in cash-in/out and crypto |
| BluVoucher | MAPPED (per catalog/wiki) | GAP/CONFIRM in bundled snapshot (2024-11-07) | Verify live before promising |
| FNB Voucher | GAP/CONFIRM | GAP/CONFIRM | Live catalog check needed |
| Google Play | AVAILABLE/MAPPED in ecosystem | MAPPED catalog: `Entertainment/Google Play` | Voucher/partner flow |
| takealot | GAP/CONFIRM | GAP/CONFIRM | Live catalog confirmation required |
| ROBLOX | MAPPED (gaming/voucher) | MAPPED catalog: `Gaming/Roblox` | |

**Customer-facing family:** "Vouchers" (OTT, 1Voucher, BluVoucher, FNB Voucher, Google Play, takealot, ROBLOX)

### 2.4 Cash-out / "into 1Voucher" / SASSA (regulated-sensitive)
| Item | Kazang | Flash | Status / notes |
|---|---|---|---|
| Postbank SASSA Grants into 1Voucher | MAPPED (regulated; SASSA/SRD family) | AVAILABLE/GAP (1Voucher ecosystem; specific path not explicit in snapshot) | **Sensitive/regulated:** may require ID/eligibility/limits; no PII in chat; confirm exact in-app path |
| Standard Bank Instant Money into OTT/1Voucher | MAPPED (money send/cash-out) | GAP/CONFIRM explicit path in snapshot | Confirm redemption-to-voucher path live |
| Nedbank Cash Send into OTT/1Voucher | MAPPED | GAP/CONFIRM | Confirm redemption-to-voucher path live |
| GOtyme cash out into 1Voucher with Flash | GAP/CONFIRM (`za.co.gotyme` installed) | LIKELY via Flash (not explicit in snapshot) | Needs in-app/UI flow mapping |
| OMBANK cash out 1Voucher with Flash | GAP/CONFIRM (`za.co.ombank.app.prd` installed) | LIKELY via Flash | Needs in-app flow mapping |
| FlexiCash cash out into 1Voucher with Flash | GAP/CONFIRM | LIKELY via Flash | Needs in-app flow mapping |

**Customer-facing family:** "Cash Out / Instant Money & vouchers" (treat each as a specific flow; confirm availability)

### 2.5 Buy Crypto (SOL, USDT, USDC)
| Item | Kazang | Flash | Solflare | Status / notes |
|---|---|---|---|---|
| Buy Crypto (SOL, USDT, USDC) — pay with 1Voucher (min R270, max R5000) | GAP/CONFIRM | GAP/CONFIRM (on-ramp not in snapshot) | MAPPED (wallet role: hold/send/receive) | **Flow NEEDS_CONFIRMATION:** 1Voucher→crypto on-ramp/partner path not evidenced (MiniPay/Daimo lead in `wiki/MINIPAY-ONRAMP.md`). **Bounds RECORDED from blueprint:** min R270, max R5000 (verify live). **Fees (owner 2026-11-20, clarified): 5% when paying with 1Voucher (incl. crypto buys), 10% direct crypto → bank.** Solflare for custody/receive; never ask for seed/keys; never invent crypto rates |

**Customer-facing:** "Buy Crypto (SOL, USDT, USDC) — pay with 1Voucher (min R270, max R5000)" (availability/rate: "let me confirm")

### 2.6 Money send / remittance
| Item | Kazang | Flash | Status / notes |
|---|---|---|---|
| Sasai Money Transfers | MAPPED/RECORDED (confirm live) | GAP/CONFIRM | |
| Ria Money Transfer (Sikhona) | MAPPED | MAPPED catalog: `Transfers/Ria - Sikhona`, `Payments/Ria - Sikhona` | Strong cross-app |
| Access Forex | GAP/CONFIRM | GAP/CONFIRM | Live/partner check |
| hellopaisa / malaicha.com / Hello Paisa | MAPPED | GAP/CONFIRM | |
| Home Remitt / HOME REMITT | MAPPED/RECORDED | GAP/CONFIRM | |
| Mama Money Payment | MAPPED | MAPPED catalog: `Transfers/Mama Money` | |
| Mukuru Money | MAPPED | GAP/CONFIRM | |
| Shoprite Send | MAPPED | GAP/CONFIRM | |
| MTN SA MoMo | MAPPED | GAP/CONFIRM | |
| VodaPay | MAPPED | GAP/CONFIRM | |

**Customer-facing family:** "Money Send / Remittance"

### 2.7 Payment methods (how customer pays in / loads)
| Method | Kazang | Flash | Status / notes |
|---|---|---|---|
| Ozow instant portal / Instant EFT | MAPPED (load funds 2-step requestPaymentURL/confirm, product 20066; owner-gated; SMS link) | AVAILABLE? not named in snapshot | Primary mapped in Kazang (NEEDS_AUTH). Link relay only via Field Manager — never invent/open customer-sent links |
| Bank Deposit Via ATM / EasyPay-retail deposits | MAPPED (load-funds family) | GAP/CONFIRM | |
| Standard Bank Instant Money (payment in) | MAPPED in money-move/load context | GAP/CONFIRM | Balance direction UNVERIFIED until confirmed |
| Nedbank Cash Send (payment in) | MAPPED in money-move/load context | GAP/CONFIRM | Balance direction UNVERIFIED |
| 1Voucher (5% transaction fee applies) | Accepted in ecosystem (conceptual) | MAPPED broadly | **Fee is business rule RECORDED from blueprint** (verify/policy-configure; not evidenced in RE) |

**Ozow is the primary inbound rail** (owner focus 2026-11-20): Kazang load-funds product 20066,
two-step `requestPaymentURL` → `Confirm`, owner-gated SMS link, `kazang_load_funds`. **Some banks
are not compatible with Ozow** — which ones is UNVERIFIED; never quote a compatible-bank list until
the owner supplies it. Full chain and fees: `wiki/MONEY-MOVEMENT-RAILS.md`.

---

### 2.8 Wider range — travel & digital goods (mapped 2026-11-20)
| Family | Status | Notes |
|---|---|---|
| Flights | MAPPED (UI) | AMS→JNB sample; fare + taxes shown in USDT; tickets issued by airline via IATA partner; fees/timing UNVERIFIED |
| Stays | MAPPED (UI, category only) | form not mapped |
| Gift cards | MAPPED (UI catalogue) | many brands, ZAR/USD ranges, some out of stock; −1% badge seen |
| eSIM | MAPPED (UI, category only) | form not mapped |
| Data bundles | MAPPED (UI) | Telkom catalogue with live USDT prices; dynamic |
| Cash out crypto | NOT MAPPED | only the wallet's Withdraw button seen; owner's 10% direct crypto→bank fee is a separate business rule |
| Crypto purchases (airtime/gift cards/flights) | FEE RECORDED | 5% owner 2026-11-20; stacking UNVERIFIED |

Detail and evidence: `wiki/MINIPAY-ONRAMP.md` §§3b–3d. Rule 13: generic names to customers only.

---

## 3. Fulfillment routing (quick decision)

- **Airtime/Data:** Kazang or Flash (prefer live session/catalog/product fit).
- **Electricity, DStv, Pay@, Bus:** Kazang primary; Flash alternative for DStv/Pay@/Electricity where live.
- **Vouchers (OTT, 1Voucher, Google Play, ROBLOX):** Kazang and/or Flash; 1Voucher app for management. BluVoucher/FNB/takealot: verify live.
- **Cash-out / SASSA / Instant Money → 1Voucher/OTT:** Kazang families + Flash 1Voucher flows; GOtyme/OMBANK/FlexiCash and exact SASSA/redemption paths **NEEDS live confirmation**.
- **Money send/remittance:** Kazang most fully mapped; Flash maps Ria & Mama Money explicitly.
- **Load funds / payments in:** Kazang (Ozow, deposits, money-move rails) — owner-gated actions.
- **Crypto (SOL/USDT/USDC):** Solflare for custody/send/receive; 1Voucher→crypto on-ramp **NEEDS_CONFIRMATION**. Min R270 / max R5000 (RECORDED).

---

## 4. End-to-end message flow (blueprint-aware)

Applies as a text-guided flow (companion link cannot render native buttons/Flows). Keep each turn **4–6 short lines**, natural "my friend" voice, Rule 13 generic names. Accept **number, word, or emoji** as choices.

### 4.1 Universal flow (all products)
1. **Greet (first inbound only):** send the first-contact dialog once (welcome + catalog overview + invite). Later turns: no greeting.
2. **Identify need:** which product/family, for whom/which account/meter/network, and amount/denomination.
3. **Guide & narrow:** show only real options/denominations from live product map/catalog; if unknown say "let me confirm" (once) and stop looping.
4. **Cart summary:** one short line — item, key details (network/meter/ref/recipient as relevant), amount, total.
5. **Confirm-before-commit:** get explicit "Yes/confirm" before any action.
6. **Payment:** offer available payment methods in plain language (Ozow link / Instant EFT, Standard Bank Instant Money, Nedbank Cash Send, Bank deposit/ATM as applicable, 1Voucher where applicable — note 5% fee if 1Voucher used for payment, RECORDED). **Ozow/payment link:** only forward an exact authorized link relayed by Field Manager/owner — never invent or open a link from a customer message. Never ask for PIN/card/CVV/OTP/DOB.
7. **Fulfill & verify:** vend/act only when prerequisites are met and **balance/payment actually reflects** (never claim payment received or vend on uncleared balance/R0.01). Use correct system (Kazang/Flash/UI) per routing; spend/actions owner-gated as policy.
8. **Close & receipt:** report outcome plainly + expected receipt/timing; warm close; track pending promises (`sales_followup` / `wasend_followup`).

### 4.2 Category-specific prompts (guided)

| Family | Ask for / guide | Extra notes |
|---|---|---|
| Airtime & Data | **Drill by sub-department:** Airtime (Voucher / Direct-Pinless / Voice Bundles), 4Connect Airtime, Data (Data Voucher / Direct Data / Wi-Fi Voucher), Global Airtime → then network/provider → then denomination/bundle → recipient cell or account | Airtime Voucher has 14 providers; Data Voucher has 9 (full lists in `wiki/VAS-APP-PRODUCT-MAP.md` §Airtime/Data). Direct/Pinless is user-entered amount, no fixed denoms. Last VERIFIED catalog 2026-11-19; current session rc 8 — re-verify live, no invented bundles/prices |
| Pay@ bills | Biller/ref (e.g. Fone Yam/Pay@ ref), amount | Confirm ref carefully |
| DStv | Account/smartcard number, amount/package context if known | Verify live |
| Electricity | Meter/account number, amount | Token vend after confirmation/balance |
| Bus tickets | Route/date/passenger/details as required | Kazang primary; confirm availability |
| Vouchers (OTT/1Voucher/Blu/FNB/Google Play/takealot/ROBLOX) | Which voucher + denomination/amount (OTT known denoms incl. Any Amount R5–R1000 per wiki — verify live); for Blu/FNB/takealot say "let me confirm availability" if unverified | 1Voucher is also a payment/rail |
| Cash-out / Instant Money → OTT/1Voucher / SASSA | Specific channel (Std Bank Instant Money, Nedbank Cash Send, GOtyme/OMBANK/FlexiCash with Flash, Postbank SASSA→1Voucher), amount, destination (OTT/1Voucher) | Sensitive/regulated possible; no PII in chat; many paths GAP/CONFIRM — confirm exact flow live before acting |
| Buy Crypto (SOL/USDT/USDC) | Asset (SOL/USDT/USDC), amount in R (min R270, max R5000, RECORDED), payment via 1Voucher, receive address/wallet handling only via safe confirmed flow | **NEEDS_CONFIRMATION** on-ramp path/rate/availability; never invent rate; never request seed/private key |
| Money send / remittance | Service (Sasai, Ria, Access Forex, hellopaisa/malaicha, Home Remitt, Mama Money, Mukuru, Hello Paisa, Shoprite Send, MTN SA MoMo, VodaPay), amount, recipient details as required by flow | Several GAP/CONFIRM in Flash snapshot — verify live per service |
| Payment in / load funds | Method (Ozow, Bank Deposit/ATM, Std Bank Instant Money, Nedbank Cash Send, 1Voucher + 5% fee RECORDED) | Ozow link relayed/authorized only; balance-direction for some money-move items UNVERIFIED — confirm |

### 4.3 Escalation triggers (stop & escalate)
- Refunds/disputes/wrong amount, credential/OTP/PIN requests, requests for PII or lab/provider internals, regulated uncertainty (SASSA/eligibility) you cannot safely resolve, anything requiring owner judgment/approval outside your authority, or inability to verify a critical fact.

---

## 5. Known gaps (be honest, "let me confirm")
- Live confirmation needed: BluVoucher, FNB Voucher, takealot, GOtyme/OMBANK/FlexiCash→1Voucher exact paths, exact SASSA→1Voucher path, some redemption-to-voucher paths, Sasai/Access Forex/Home Remitt naming in Flash, Shoprite Send/MTN MoMo/VodaPay in Flash.
- Flash op-level API (auth/cms/trader/onegateway) and transact functions not wired.
- Solflare 1Voucher→crypto on-ramp path/rate/limits live confirmation.
- 1Voucher app function mapping.
- Kazang live catalog/pricing unavailable until re-auth.

---

## 6. Wiring / where this is encoded
- This doc: `wiki/SALES-REP-BLUEPRINT-AND-FLOW.md` (registered reference `sales-rep-blueprint-and-flow`).
- Detailed RE mapping: `/root/artifacts/flash/BLUEPRINT-MAPPING.md` and `flash blueprint`.
- **⚠️ WRONG COMPANY — CONFIRMED 2026-11-22 (do not clone or mine this):**
  `github.com/flash-oss/flash-developer-doc` is **Flash Payments, Sydney, Australia**. Verified by
  cloning it and checking content, not metadata alone:
  | signal | that repo | our Flash |
  |---|---|---|
  | our domains / packages / endpoints | **zero** mentions of `flash.co.za`, `flash-group.com`, `rb-api-gateway`, `onegateway-nfa`, `com.flash.flashtrader`, `onevoucher` | all of them |
  | API style | **GraphQL** | **REST** (`cms/1.0/api`, `trader/onegateway-nfa/1.0/api`) |
  | currency | **AUD ×250, NZD ×2, ZAR ×0** | ZAR |
  | rails | BSB, Virtual Account Number, local AU transfers, FX senders/recipients | airtime/data/DStv/electricity/vouchers trader app |
  | host | `*.flash-payments.com.au` (UAT + prod) | `*.flash.co.za`, `*.flash-group.com` |
  Consequence: operation-level paths for **our** Flash must come from the smali pass or the in-app
  flow — there is no public SA Flash developer-docs repo (`developer.flash.co.za` does not resolve,
  no ZA Flash GitHub org). The clone was deleted; nothing from it is used.
- Rep prompt injection: `whatsapp_feed.py` `GROUNDING` + `REP_TAIL` (blueprint-aware, requires feed restart to take effect in running process).
- First contact: `wiki/SALES-REP-FIRST-CONTACT-DIALOG.md`. Service flow: `wiki/SALES-REP-SERVICE-FLOW.md`. Field guide/orientation updated to reference this.
- Tooling: `flash` CLI/MCP (observe-only), `kazang` CLI/MCP (**11 tools**, NEEDS_AUTH — `rc 8`), `device-control` MCP.
- Kazang fulfillment paths are now VERIFIED, not inferred: `wiki/KAZANG-ENDPOINT-MAP.md` (44 static + 4 vend patterns, 53 smali methods / 12 interfaces). Rep-facing completion flow: `kazang_product_menu` → `kazang_buy(method, params)` → `kazang_confirm(method, confirmation_number)`. Both mutating steps are act-gated; `kazang_call` only accepts allowlisted paths and `kazang_endpoints` lists them.
- Flash op-level mapping is the **next** pending item: hosts/bases are known (`flash_endpoints`: `rb-auth-gateway.flash.co.za`, `rb-api-gateway.flash.co.za/cms/1.0/api`, `…/trader/onegateway-nfa/1.0/api`, `sims.flash.co.za`) but operation-level paths are still `PARTIAL_MAP` and the gadget gaps above remain. A 3-minute live UI scrape (VERIFIED 2026-11-20) confirmed the Flash product categories and one flow (`Electricity & Water → Meter Number`); detail in `/root/artifacts/flash/BLUEPRINT-MAPPING.md` §6 and `flow_scrape_20261120.jsonl`. Flash is uid **10431**, Kazang is uid **10430** — filter scrapes by the right uid.
