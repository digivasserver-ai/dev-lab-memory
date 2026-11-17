# Three more passes on how humans use/talk about these products & their problems

Owner request 2026-11-17: "do it again 3 times, use different sources." Each pass
below used a DIFFERENT source class than the original (Kazang support portal +
lab WhatsApp). All VERIFIED 2026-11-17. INTERNAL orientation — rule 13 applies to
customer replies (generic names only, no partner/endpoint internals).

## PASS A — source: lab's own WhatsApp-bot benchmark + INBOX (real portal patterns)
Source: `wiki/WHATSAPP-BOT-BENCHMARKS.md` + INBOX (VERIFIED webfetch/fetch 2026-10-30).
How real SA portals are entered and talked to:
- **SARS**: entry is a bare `Hi` (zero learning curve); then a text menu; then
  progressive in-chat data collection (SA ID + tax reference); outcome confirmed
  redundantly by SMS; **status queries are a first-class menu item**.
- **KFC SA "Chat Commerce"**: customers reply with a **number, a word, or an
  emoji** — no fixed menu wording required.
- **Two-pot portals (Sanlam/Momentum/NMG)**: WhatsApp is for education/status;
  the actual money action stays in the fund portal (off-chat).
- Cross-cutting truths for our rep: accept `Hi`/numbers/words/emoji as valid
  input; confirm-before-commit; status is a first-class need; menus grow
  incrementally; receipts may go to a second channel. Honest caveat: those run
  on the official WhatsApp Business Platform; we ride a companion link, so
  menus must be plain text (no interactive widgets).
- Human lesson: people don't type polished requests — they send one word, a
  number, an emoji, or "how much". The rep must map terse input to a product and
  ask ONE clarifying question.

## PASS B — source: Ozow's OWN FAQ (a partner payment provider, public site)
Source: `ozow.com/faq` via webfetch (VERIFIED 2026-11-17). Genuine consumer
vocabulary for EFT/payment problems, directly relevant because Ozow is one of
our load-money rails:
- "What is an EFT?" answered in plain language — money account→account,
  digitally; "Instant/Automated EFT" = streamlined (reference/amount pre-filled,
  only account + OTP asked). **People call it "pay by bank" / "EFT".**
- Benefits phrased as human pain-points: *no cards needed, no registration,
  no new passwords, no need to memorise account/branch/reference, no Proof of
  Payment needed, faster delivery* (merchant notified immediately).
- Real problem phrases + answers:
  - **"invalid token error"** → temporary password expired; use Forgot Password.
  - **"bank validation error"** → re-check/update banking details at signup.
  - **"why didn't my OTP arrive?"** → wrong cellphone number or Resend SMS.
  - **"funds deducted but not reflecting"** → download proof of payment from
    banking app, contact the merchant — *Ozow holds no funds, it's a gateway*.
  - **"I cancelled but was charged"** → confirm with merchant + contact bank.
  - **"unsuccessful top-up"** → insufficient funds, lost connectivity, or bank
    downtime; retry.
  - **"Biometrics Cancelled"** → reopen app / use manual login.
  - Selfie verification fails → ID/selfie mismatch with Home Affairs; needs SA
    Smart ID; two attempts then support.
- Ozow supported banks named: Capitec, FNB, Standard Bank, ABSA, Nedbank,
  TymeBank, Investec, Bidvest, African Bank. No monthly/activation fee; payer
  pays nothing to Ozow (bank may charge); funds same day or standard EFT rules.
- Human lesson: customers describe symptoms ("money gone, nothing showing"),
  not causes. The rep must recognise "deducted but not reflecting" → proof of
  payment + merchant + bank framing, and never claim we hold the money.

## PASS C — source: SARS WhatsApp Terms & Conditions (a regulator, public site)
Source: `sars.gov.za/.../whatsapp` via webfetch (VERIFIED 2026-11-17). Different
lens — the **rules/rights language** that shapes what a service may say to a
customer on WhatsApp:
- WhatsApp = an "electronic address"; a message from a user's number is treated
  as sent by them personally; user responsible for accuracy.
- Security duties: keep the channel confidential; report compromise within
  24h; info about *another person* accidentally received must be disclosed and
  **not retained or shared** (strong PII norm → reinforces our rule 12).
- POPIA / privacy: personal info protected; only used for the stated purpose.
- IP: no reverse engineering / copying of the service. Service may be
  unavailable; user still liable — use alternative channels.
- Human lesson: even a friendly WhatsApp channel sits inside a legal frame —
  identity, privacy, no-sharing-of-others'-data, no-overpromising. This is why
  our rep's rule 12 (no leaks) and rule 13 (no internals) are not optional.

## Combined takeaway for the rep
1. Input is terse and messy (Hi / "price" / a number / emoji / typo) — decode,
   don't assume; ask one clarifying question.
2. Customers report symptoms ("deducted but not showing", "no OTP", "invalid
   token"), not causes — map to the right first-line framing from Pass A/B.
3. Status/confirmation is a first-class need; confirm before any commit; give
   receipts/ETA.
4. Legal/PII frame (Pass C) is real: identity, privacy, never reveal others'
   data, never overpromise — our rules 12/13/14 encode this.
5. Still binding: generic product names to customers (rule 13); betting = 18+ &
   non-refundable (rule 14); no spend without explicit owner go.

## Evidence
- VERIFIED: webfetch ozow.com/faq, sars.gov.za WhatsApp T&C; local
  WHATSAPP-BOT-BENCHMARKS.md + INBOX; all 2026-11-17.
- POLICY: no secret values; no endpoint/partner internals to customers.
