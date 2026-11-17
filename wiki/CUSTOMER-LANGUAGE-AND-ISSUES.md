# How humans talk about these products & their problems (day-to-day language)

Compiled 2026-11-17 from REAL sources: the company's own troubleshooting/FAQ
pages (verbatim error messages vendors/customers use) + actual WhatsApp inbound
in this lab. This is the vocabulary the sales rep must recognize so a customer's
plain description maps to the right product and the right first-line response.
INTERNAL orientation — rule 13 still applies to customer replies (generic names).

## 1. How customers refer to products in day-to-day speech
- They rarely say the formal product name. They say the **need**:
  - "load airtime" / "top up" → airtime/data
  - "electricity" / "lights" / "prepaid meter" / "tokens" → electricity (they care
    about the meter number and amount, not the provider)
  - "1 voucher" / "a voucher" / "Blu" → voucher brands (1Voucher, BluVoucher)
  - "betway R30" / "bet voucher" / "supabets" → gaming/betting top-up (we reply
    generically: "gaming voucher")
  - "send money" / "cash out" / "MoMo" / "Mukuru" → money transfer
  - "bus ticket" / "ticketpro" → bus travel
  - "DStv" → DStv payment; "decode" / "explosion" are colloquial but not in our
    captured traffic
- Real WhatsApp phrasing seen in this lab (verbatim, 197 inbound scanned):
  - "How much" (rowid 2539) — price enquiry with no product named
  - "Price" (2671) — same, terse
  - "Are there any 1 vouchers" (2813) — product named informally
  - "4 random" → "Sorry typo rand" (2815/2816) — typos; rep must clarify calmly
  - "Betway R30" (2808) — brand + amount in one breath
  - "Let's try again from the top" / "Hi" (repeated) — restarting, frustrated
- Lesson: **clarify the need, don't assume**; accept typos; map slang to product
  internally; reply with the generic product name + a question.

## 2. Common problems & how people describe them (company's own error vocabulary)
### Electricity
- "no electricity" / "lights out" in the community groups (rows 2507/2512) is a
  *municipal* outage, not a vending failure — distinguish before promising.
- Real vendor issues from the FAQ: **whitelist / blacklist** (municipality removed
  vendor → cannot vend; "defaulted on electricity transactions"), meter **key
  change / TID update** (Eskom), electricity **reversal** process.

### Kazang Pay / card transactions — the richest real problem language
These are the exact error strings a vendor/customer will say; recognize them:
- **"No Issuer" / "No Such Issuer"** → no Merchant ID (MID) allocated yet; auto-
  fixes after midnight; SLA none.
- **"Error Processing Transaction"** → device lost its keys (tampered/damaged);
  fix = KMS app → "Get key" (key injection); needs strong network; whitelist
  error escalates (24h).
- **"Serial Number is not linked to your profile"** → refurbished/another
  vendor's device, app data not cleared; fix = clear KP app data (Settings →
  Apps → Kazang Pay → Storage → Clear data) then re-register.
- **"Transaction Did Not Settle" / "not getting settlements"** → statuses
  "Successful" (captured, will settle) vs "Settled" (funds in account); causes:
  busy periods (KPIS ~40k settlements/hr), bad network (vendor/bank/Kazang),
  bank server downtime, or transaction failed → auto-refund 24–48h with no slip.
  Check Content Ready → Accounting → Account Settlement History. Escalate if
  still "successful" after 24h (SLA 24–72h).
- **"Response code" / "Error Code 05"** → bank declined; customer must contact
  their bank; if ALL cards fail, escalate.
- **"Unable to decrypt sensitive information"** → key injection; whitelist.
- **"Registration Service Error" / "Could Not Retrieve User Profile"** → check
  KP approval, then escalate (24–48h).
- **"Account Login Attempt Failed"** → clear app data, re-register, switch
  network; escalate if persistent.
- **"Transaction Cancelled"** → check for Kazang Pay updates, good network.
- First-line vs escalation: the company insists first-line troubleshooting be
  completed and recorded BEFORE escalating to Kazang Pay Support
  (kpsupport@kazang.com), with named SLAs.

### Betting
- "non-refundable" — LottoStar voucher cannot be reversed; escalate to Trusted
  Centre. Customer must register on the betting site; 16-digit PIN.

## 3. How the rep should respond (mapping to our rules)
1. Decode the plain phrase to the product family (section 1) — internally only.
2. Confirm the need + ask the one missing detail (amount, meter number, recipient).
3. For problem reports: match the error phrase (section 2) to first-line guidance,
   use calm/specific language, and escalate only per the company's own path —
   never claim a fix we can't perform, and never reveal the provider/endpoint
   (rule 13). For regulated categories apply rule 14.
4. Never invent a price or availability; "let me confirm" is the correct answer.

## Evidence
- VERIFIED: webfetch of Kazang electricity FAQ + Kazang Pay troubleshooting guide
  (verbatim error strings/SLAs); scan of 197 inbound WhatsApp messages in lab.
- POLICY: generic product names only to customers (rules 12/13); rule 14 betting.
