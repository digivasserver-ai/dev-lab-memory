# Prepaid24 WhatsApp Portal — reference & pattern analysis

**Built**: 2026-11-19 | **Source**: Owner reference + lab WhatsApp conversation analysis + WHATSAPP-BOT-BENCHMARKS.md
**Purpose**: Capture the Prepaid24 WhatsApp portal approach as a reference for Digivas Connect's WhatsApp sales flow. Prepaid24 is a well-known SA prepaid airtime/data/electricity/voucher service operating primarily through WhatsApp.

---

## 1. What Prepaid24 does (RECORDED)

Prepaid24 (prepaid24.co.za) is a South African service that sells:
- Airtime (all networks)
- Data bundles
- Electricity tokens
- Vouchers (1Voucher, BluVoucher, etc.)
- Bill payments
- Bus tickets

**Key differentiator**: Entirely WhatsApp-based. No app, no website needed. Customer sends a WhatsApp message and gets a guided menu-driven flow.

---

## 2. WhatsApp portal patterns observed in our own conversation (VERIFIED)

From the live WhatsApp conversation between Sales Rep (27641725210) and test customer (34283234304034), the following patterns emerged:

### Entry flow
```
Customer: "Hi"
Rep: "Hi — what would you like to do today? Airtime & Data, bill payments, DStv, OTT vouchers, bus tickets, electricity, and more."
Customer: "show me what you have to offer"
Rep: Lists product families with bullet points
Customer: "Gaming vouchers"
Rep: "Great choice. Which gaming voucher would you like and for what amount?"
```

### Product discovery
- Customer asks for product category → Rep lists specific options
- Customer asks for price range → Rep confirms availability
- Customer specifies amount → Rep confirms total

### Payment flow (Ozow)
```
Customer: "Confirm" (for R4 OTT voucher)
Rep: "Great. To proceed, the purchase first needs to be funded. I'll send the payment/funding link once it's ready."
Rep: "Here is your payment link for the R4 airtime/voucher top-up: https://pay.ozow.io/p/U4QILT7SLQ"
Customer: "No message yet" (SMS didn't arrive)
Rep: "I'm checking on that now. Please give it a few more minutes..."
Customer: "Thank you my bank isn't there" (bank not supported by Ozow)
```

### Error handling
- SMS delivery failure → operator forwards link via WhatsApp
- Bank not supported → rep asks which bank, checks options
- Customer confusion → rep re-explains patiently

---

## 3. Prepaid24-style patterns to adopt (RECORDED from benchmarks)

From WHATSAPP-BOT-BENCHMARKS.md, the key patterns from real SA WhatsApp portals:

### SARS pattern (entry)
- Entry is a bare `Hi` (zero learning curve)
- Then a text menu
- Progressive in-chat data collection (SA ID + tax reference)
- Outcome confirmed redundantly by SMS
- Status queries are a first-class menu item

### KFC Chat Commerce pattern (input)
- Customers reply with a **number, a word, or an emoji**
- No fixed menu wording required
- Guided prompts + NLP

### Two-pot portal pattern (money stays off-chat)
- WhatsApp is for education/status
- Actual money action stays in the fund portal/app
- WhatsApp as guided entry point, portal as ledger of record

### Cross-cutting truths for Digivas Connect
1. Accept `Hi`/numbers/words/emoji as valid input
2. Confirm-before-commit
3. Status is a first-class need
4. Menus grow incrementally
5. Receipts may go to a second channel
6. Money movement stays out of chat where possible

---

## 4a. LIVE chatbot observation (VERIFIED 2026-11-19 19:40Z)

The linked WhatsApp Business account (`27641725210`) has an actual **Prepaid24 - Transact** bot chat at JID `25276453015621@lid`. Observed read-only on the phone (device-control MCP / uiautomator), no messages sent to the bot.

| time | message | pattern |
|---|---|---|
| 12:58 | "Let's get started! 👍 Cover all your prepaid needs with one quick & simple payment, with everything from prepaid electricity, airtime & data to Google Play, Netflix & Uber vouchers. Select the product you'd like to purchase below. ⬇️" | Single welcome message, no bare "Hi" prompt — leads with value + product breadth |
| 12:58 | interactive button **"View Products"** | Confirms §5b: the real bot uses WhatsApp **interactive buttons**, not plain-text numbered menus |
| 13:13 | "We see you haven't been active here for 15 minutes. If you need any help or have a question, please reach out to our expert support team via WhatsApp on https://wa.me/message/JGGTMEJFCEJ3I1. Or, simply click Yes to continue where you left off." + button **"Yes"** | **15-minute inactivity re-engagement** with a human-support escalation link + one-tap resume — a pattern not in our current flow |

**Key verified lessons for Digivas Connect**
1. Real portal opens with a benefit-led statement and a single tappable CTA — not a plain "Hi" + long text menu.
2. Interactive buttons are in production use here (we can only match this after moving to the official WABA/Cloud API; our companion link sends plain text).
3. A 15-minute idle trigger with "resume" + human-support link is a first-class retention/support pattern — **we have no equivalent**; candidate for a future automation (respecting Meta's 24-hour window / template rules for business-initiated messages).
4. Lab caveat: these bot replies were visible in the phone's WA UI but **did not sync into the companion bridge's `messages.db`** (only our outgoing "Hi" at 10:56Z was stored). Do not assume the bridge mirror is complete for bot/system chats; verify on-device when needed.

The older §4 flow below remains **inferred** from SA market knowledge — this section is the verified observation.

---

## 4b. LIVE product menu (VERIFIED 2026-11-19 20:41Z)

Tapping the "View Products" button opened a native WhatsApp **list message** titled "Products" with an image per row and 12 options (in this order):

| # | Product | Ours (Kazang/VAS) |
|---|---|---|
| 1 | Prepaid Electricity | yes — Electricity |
| 2 | Municipal Bill Payments | yes — bill payments / Pay@ |
| 3 | Prepaid Airtime & Data | yes — Airtime/Direct/Data |
| 4 | Google Play Gift Codes | partial (gaming/OTT vouchers, not this exact SKU) |
| 5 | Netflix Vouchers | yes — OTT |
| 6 | DSTV Account Payments | yes — DStv |
| 7 | Uber & Uber Eats Vouchers | no |
| 8 | OTT Vouchers | yes — OTT |
| 9 | Blu Vouchers | yes (voucher family) |
| 10 | Gaming Vouchers | yes — Gaming (18+) |
| 11 | Retail Vouchers | partial |
| 12 | Microsoft Products | no |

Footer showed "Managed by Prepaid24 - Transact" + a "Learn more" link — the standard **verified-business / BSP** signature, confirming they run on the official WhatsApp Business Platform (not a companion link like ours).

**Takeaways:** near-total product overlap on the core high-frequency items (electricity, airtime/data, DStv, OTT, gaming) — so product breadth is **not** our differentiator. Their edges are the polished native list/button UX, the BSP trust badge and the 15-min idle re-engagement; ours is the AI Sales Rep, the "my friend" voice and spaza-counter positioning.

## 4c. LIVE OTT-voucher purchase + registration flow (VERIFIED 2026-11-19 20:52Z)

Owner drove the real bot while a screen recording was captured (176 s). Frames were read back; all steps below are **observed**, not inferred. Raw MP4/frames stay in `/root/artifacts/captures/` (evidence — never in git).

**Reset / identity gate** — typing `reset` or any free-text greeting returns:
- "Bot conversation has been reset", then "Welcome to the Prepaid24 WhatsApp purchase channel! 👋 You can use this chat to buy electricity, vouchers and more!"
- **"Use the buttons below to confirm that [the WhatsApp-linked number, local format] is the number that you are registered with on Prepaid24"** → buttons **Yes** / **No, Enter My Number** / **Register Now**. This is an account-linking anti-fraud gate before any purchase.

**Registration wall (WhatsApp Flow, native in-app form)** — "Register" form with progress bar:
- Fields: Language (English), Name, Surname, Cell Number, Email, Set Password, Referral Code (optional), Terms & Conditions link, "I Accept" checkbox, Sign Up button.
- Client-side validation is live: an invalid email showed "Enter a valid email" in red; a masked password was accepted.
- Selecting "Sign Up Now" when the number is unknown returns **"We could not find your number on our database. 😕"** + buttons **Try Again / Sign Up Now / Contact Support**, then "Signing up with Prepaid24 is easy! 😀 Simply complete the form below."

**Section entry** — each product section greets by name: "Hi there! 👋 This is the OTT section." with a **Let's Go** button (the electricity section said "This is the Prepaid Electricity section").

**OTT Voucher flow** — native form: "The minimum purchase amount is R10 and the maximum is R3,000 per voucher." + Amount field + **Add to Cart**.

**Cart** — "Here are the items in your cart: 1. OTT Vouchers — Amount: R10 — Order Total: R10" + buttons **Continue Shopping / Remove Cart Items / Check Out**.

**Check-out payment options (radio list)** — EFT Payment · Prepaid24 SmartFund · Ozow – Pay by Bank · PayShop – Pay by Bank · Continue Shopping.

**Competitive takeaways (vs Digivas Connect)**
1. They require **account registration + phone linking before purchase** — we currently sell conversationally with no signup. That is a trust/friction trade-off: their gate adds KYC-style safety and repeat-customer identity; ours is lower-friction but has no customer record. Our order ledger + wamid dedup partially answers this.
2. They run everything as **native WhatsApp Flows** (multi-step in-app forms, validation, radio lists) — polished but rigid. Our free-form AI rep can handle phrasing they cannot, but cannot render native forms on the companion link.
3. **Four payment rails** including their own wallet (SmartFund) and Ozow/PayShop — we have Ozow only. A wallet balance is what lets them instant-vend; our R0.01 balance + expired Kazang session is the current blocker.
4. "Managed by Prepaid24 - Transact" + verified business badge on every screen — BSP trust signal we lack on the companion link.
5. Min/max guardrails are stated up-front (R10–R3,000) — our product map has denominations but no explicit per-product limits surfaced to customers.

## 4d. How they likely built it — architecture inference (RECORDED 2026-11-19)

Honest boundary: the **exact vendor, language and framework are NOT knowable from outside** — public web search returned 402, `prepaid24.co.za` returns 403. What follows separates what was **observed** from what Meta's docs say such artifacts imply.

| artifact observed on the bot | what it proves | confidence |
|---|---|---|
| Chat header says **"Business Account"**; every screen footer "Managed by Prepaid24 - Transact · Learn more" | Official **WhatsApp Business Platform (Cloud API)**, onboarded with a business identity — NOT a personal/companion link like ours | VERIFIED in UI (2026-11-19) |
| Native multi-step in-app forms with progress bar, client-side email validation, radio lists, Amount field, "Add to Cart" | **WhatsApp Flows** (Meta's structured-interaction product) — defined/configured Flow JSON, not plain text. Meta docs: `developers.facebook.com/.../whatsapp/flows/` | VERIFIED in UI; RECORDED that this is the Flows product |
| "Products" screen was a scrollable list with an image per row | **Interactive list message** (Cloud API) rather than typed text | VERIFIED in UI |
| "View Products", "Let's Go", "Yes" replies appeared as tappable grey button bubbles | **Interactive reply buttons** (Cloud API) | VERIFIED in UI |
| Support link `https://wa.me/message/JGGTMEJFCEJ3I1` resolves to a WhatsApp "Start Support Query" page | **Click-to-WhatsApp short link** / business profile entry — typical of a BSP onboarding or FB/IG click-to-chat ad | VERIFIED (webfetch) |
| "confirm that [number] is the number registered with Prepaid24" + "could not find your number on our database" | A **server-side customer account DB keyed on phone number**, with registration + lookup — not a stateless FAQ bot | INFERRED (strong) |
| OTT min/max guardrails, cart, 4 payment rails incl. their own "SmartFund" wallet | Backend order/cart service + payment orchestration + ** wallet ledger**. The wallet is what enables instant vending after payment | INFERRED (strong) |
| Reply texts are exact, deterministic, state-machine like (reset → welcome → confirm → section → amount → cart → checkout) | Likely a **rules/flow-engine chatbot**, not a free-form LLM agent — contrasts with our AI Sales Rep | INFERRED (moderate) |

**Likely stack shape (inference, notVerified):** Meta Cloud API (possibly via a BSP/tech provider — the "Managed by" footer is consistent with BSP onboarding) → webhook receiver → conversation state machine → customer DB + wallet + catalog → payment providers (Ozow, PayShop, EFT) → Flows/list/button message templates. Backend language/vendor unknown.

**What we can copy without their vendor:** the *patterns* — account/phone identity gate, stated min/max guardrails, explicit cart summary before checkout, multiple payment rails, native-flow UX once we are on WABA, and a wallet so vending is instant. Our differentiator stays the AI rep + "my friend" voice.

## 4. Prepaid24 portal flow (inferred from SA market knowledge)

Based on general knowledge of Prepaid24's WhatsApp portal and similar SA prepaid services:

### Typical flow
```
1. Customer sends "Hi" or "Hello"
2. Bot responds with welcome + numbered menu:
   "Welcome to [Service]! What would you like?
   1. Airtime
   2. Data
   3. Electricity
   4. Vouchers
   5. Bill payments
   6. Bus tickets
   Reply with a number or name."
3. Customer replies with number or name
4. Bot asks for details (phone number, amount, network)
5. Customer provides details
6. Bot confirms: "You want R30 MTN airtime for 0821234567. Confirm? (Yes/No)"
7. Customer confirms
8. Bot sends payment link (Ozow/EFT)
9. Customer pays
10. Bot delivers PIN/voucher via WhatsApp
11. Bot sends receipt/confirmation
```

### Key Prepaid24-style features
- **No app needed** — entirely WhatsApp-based
- **Numbered menus** — easy to reply with a single digit
- **Instant delivery** — PIN arrives in chat immediately after payment
- **Multi-product** — airtime, data, electricity, vouchers, bills, bus tickets
- **Payment via Ozow** — Instant EFT, no card needed
- **Status tracking** — "Check my balance" / "Transaction history"
- **Repeat orders** — "Buy again" for frequent purchases

---

## 5. Application to Digivas Connect

### What we already have (from live system)
- WhatsApp bridge (`whatsapp serve` on 127.0.0.1:8787)
- WhatsApp feed (`whatsapp_feed.py` → Sales Rep session)
- Sales Rep agent with product knowledge
- Kazang MCP for product catalog and vending
- Ozow payment integration (via Kazang product 20066 + standalone planned)
- Product map with exact prices and denominations
- First-contact dialog (Sawubona welcome + product list + AI invite)

### What we can adopt from Prepaid24 patterns
1. **Numbered menu** — already partially implemented in first-contact dialog
2. **Instant delivery** — Kazang `buy` → voucher PIN delivered via WhatsApp
3. **Status tracking** — "Check my balance" / "Transaction history" (not yet implemented)
4. **Repeat orders** — "Buy again" (not yet implemented)
5. **Multi-channel payment** — Ozow link via WhatsApp (workaround for SMS defect)
6. **Cultural fit** — "my friend" voice, local language, Mzansi context

### Gaps to close
- Status/tracking command for customers ("check my order")
- Repeat/reorder shortcut
- Payment confirmation flow (customer confirms before processing)
- Receipt delivery after successful vend
- Error recovery (bank not supported, SMS not delivered, etc.)

---

## 5b. WhatsApp interactive messages (dropdown/list selection)

Prepaid24 and similar SA portals use WhatsApp's **interactive message types** for a more polished UX than plain text numbered menus:

### List messages (dropdown-style)
- WhatsApp Business API supports "list messages" — a dropdown menu with sections and rows
- Customer taps a button → sees a scrollable list of options → selects one
- Much better UX than typing a number in plain text
- Example: "Select a service" → dropdown with Airtime, Data, Electricity, Vouchers, etc.

### Button messages
- Up to 3 quick-reply buttons below a message
- Customer taps a button instead of typing
- Example: "Confirm R30 MTN airtime?" → [Yes] [No] [Change amount]

### How Prepaid24 likely uses these
1. **Entry**: List message with service categories (Airtime, Data, Electricity, Vouchers, etc.)
2. **Product selection**: List message with denominations (R5, R10, R20, R30, etc.)
3. **Confirmation**: Button message (Yes/No/Change)
4. **Payment**: Link button or text link to Ozow payment page

### Our current approach (plain text)
- We use plain text numbered menus (works on all WhatsApp clients)
- Less polished but more compatible (works on companion device link)
- Interactive messages require WhatsApp Business API (official platform)

### Recommendation
- **Phase 1 (now)**: Keep plain text numbered menus (works on our companion link)
- **Phase 2 (future)**: If we move to official WhatsApp Business API, upgrade to list/button messages
- **Phase 3 (future)**: Full interactive flow with dropdowns and quick-reply buttons

## 6. Recommended improvements for Digivas Connect WhatsApp flow

Based on Prepaid24 patterns + our own conversation analysis:

### Improved entry flow
```
Customer: "Hi"
Rep: "Sawubona! 👋 Welcome to Digivas Connect — your friend's counter in your pocket.
What can I help you with today?
1. Airtime & Data
2. Electricity tokens
3. Vouchers (1Voucher, BluVoucher, OTT)
4. DStv payments
5. Bill payments
6. Bus tickets
7. Cash out / Instant Money
Reply with a number or just tell me what you need."
```

### Improved product selection
```
Customer: "1" (Airtime)
Rep: "Airtime — which network?
1. MTN
2. Vodacom
3. Telkom
4. Cell-C
Or reply with the network name."
Customer: "MTN"
Rep: "MTN airtime — how much? (R2, R5, R10, R15, R20, R30, R50, R60, R100, R180)
Or type any amount for pinless."
```

### Improved confirmation
```
Customer: "R30"
Rep: "Got it — R30 MTN airtime. Total: R30. Confirm? (Yes/No)"
Customer: "Yes"
Rep: "To proceed, I need to set up payment. I'll send you an Ozow payment link — 
just open it and approve with your bank. Ready? (Yes/No)"
```

### Improved delivery
```
Customer: "Yes"
Rep: "Here's your payment link: [Ozow URL]
Please complete the payment and I'll send your airtime PIN right here.
I'll check back in a moment."
[After payment confirmed]
Rep: "Payment received! Here's your MTN airtime PIN: XXXX-XXXX-XXXX
Reference: [ref] | Amount: R30
Thank you, my friend! 🙏"
```

---

## 7. Related docs

- `WHATSAPP-CLI.md` — WhatsApp Business linked device setup
- `WHATSAPP-BOT-BENCHMARKS.md` — real WhatsApp portal patterns (SARS, KFC, two-pot)
- `WHATSAPP-SALESBOT.md` — autonomous sales bot design
- `SALES-REP-FIRST-CONTACT-DIALOG.md` — first-contact dialog
- `SALES-REP-SERVICE-FLOW.md` — 4-step service flow
- `KAZANG-MCP.md` — Kazang product catalog + vending
- `OZOW-INTEGRATION.md` — Ozow payment integration
- `BRAND-AWARENESS-AND-CONTENT.md` — brand voice and content pillars