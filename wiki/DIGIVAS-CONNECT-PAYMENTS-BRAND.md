# BRAND.md — "Dracula, payment-grade"

**Owner:** digivas · handle `@digivas` · *Digivas Software — registered South African business* · `github.com/digivasserver-ai`
**Scope:** Digivas Connect — a Dracula-themed South African payments platform for vouchers, banking and travel.
**Locked identity lines:** *"1 Voucher that does it all."* · *"Universal voucher merchant."*

> This document supersedes the palette rationale for the **payments** scope. The sibling
> *Digivas Connect Streaming* (the CloudStream rebrand, `com.digivas.confirm`) keeps its own
> identity — same house, different product. Two products, one palette family, one signal colour.

---

## 1. Brand decision — Dracula, payment-grade

The dark terminal skin is not negotiable: it comes from the lab's own `devcard` signature
(`/root/devcard-signature/signature.json`, theme `terminal-dark`). What *is* negotiable is
how it reads. An unweighted Dracula terminal reads **crypto-bro**; a payments product must read
**trusted**. The gap is closed with four rules, and no extra colour.

1. **One signal colour.** `#FF79C6` marks *interactive / live* only — links, focus rings, active
   nav, the "connect" glyph. Never a status colour, never a background for a content block.
2. **Money is the loudest thing on the screen.** Amounts are monospace, `tabular-nums`, the
   largest type on the view, always prefixed `R`. Everything else recedes.
3. **The receipt is the brand.** Every completed action ends in a **receipt strip** — dashed
   perforation, mono detail lines, a status line. This is the payoff moment and the thing users
   screenshot and share. Vouchers, top-ups, bus tickets, crypto purchases all end the same way.
4. **Terminal framing, not terminal decoration.** The `>` prompt prefixes section labels and the
   wordmark — as *syntax*, not as costume. No scanlines, no glow, no matrix, no neon gradients.

Legitimacy is carried by **chrome, not colour** — because the palette is dark, trust must be
stated, not implied:
- Registered-business line in every footer.
- Transaction receipts with reference numbers, fee and ETA **before** confirm.
- `Verified merchant` badge and a support contact in the Merchant Portal.
- Responsible-gambling notice wherever betting brands are sold (see §6).
- Crypto sold as **rate + expiry window**, with no investment language.

---

## 2. Brand architecture

```
Digivas (house — registered SA business)
├── Digivas Connect ................. payments platform  ← this document
│   ├── Connect Wallet .............. balance, Add to balance
│   ├── Connect Vouchers ............ universal voucher store
│   ├── Connect Travel .............. bus booking
│   ├── Connect Load ................ Ozow Instant EFT, EFT, crypto
│   ├── Connect Cash ................ Nedbank Cash Send, Standard Bank Instant Money, cash-out
│   ├── Merchant Portal ............. issue / redeem / reconcile
│   └── WhatsApp Merchant ........... sell over WhatsApp
└── Digivas Connect Streaming ....... the CloudStream rebrand (separate identity)
```

Module names are nouns, always carrying the connect glyph. Users say *"buy a voucher"*, the
receipt says *"Connect Vouchers"*.

---

## 3. The mark

**Keep the existing connect-glyph DNA** (play triangle whose notch reads as the caret `>`, one
broadcast arc). For payments, add one idea only: **the perforation**.

- **Primary mark:** the `>`-caret notch, sitting inside a rounded **ticket** whose right edge is
  a dashed perforation. Play, connect, node, and voucher — one mark.
- **Wordmark:** `digivas connect` lowercase in monospace; `connect` in signal pink, `digivas` in
  fg. The prompt prefix `>` is part of the lockup, not decoration.
- **Launcher icon / favicon:** the ticket-caret mark, onyx, one pink signal element. Legible at
  48 px — a requirements for both the APK and shop listings.

---

## 4. Palette

| role | value | rule |
|---|---|---|
| base / app background | `#1E1E2E` | |
| deep / header + player chrome | `#12121C` | header bar, download sheet |
| raised surface / card | `#2A2B3C` | |
| border / divider / perforation | `#383A4A` | dashed strokes use this |
| **signal (primary)** | `#FF79C6` | interactive only |
| signal secondary / links | `#BD93F9` | |
| money in / paid / credited | `#50FA7B` | |
| money out / debited | `#FF5555` | |
| pending / attention | `#F1FA8C` | sparingly, never for errors |
| text primary | `#F8F8F2` | **amounts** |
| text secondary | `#8B8DA3` | labels, helpers |
| disabled / meta | `#6272A4` | references, timestamps |

**Hard rules:** pink never means status. Green/red mean money direction and nothing else — no
gambling "win/loss" green-gold palette anywhere in the product. One accent per screen.

---

## 5. Typography

| context | face |
|---|---|
| amounts, voucher PINs, references, wallet addresses | `SF Mono`/`Cascadia Code`/`Monaco`, `tabular-nums` |
| headings, body, buttons | Inter or Manrope |
| wordmark, section labels, terminal prompts | monospace, lowercase, `>` prefix |

The break from *"mono everywhere"* to *"mono for data, sans for humans"* is what moves the
product from hacker-tool to payment-grade. Section labels: `> wallet`, `> vouchers`,
`> travel`, `> load funds`, `> cash out`.

---

## 6. Payment methods — as displayed in checkout

| method | display name | notes |
|---|---|---|
| 1Voucher | **1Voucher** | enter amount, `R0.00` placeholder, min R10 |
| BluVoucher | **BluVoucher** | same amount field pattern |
| Easyload | **Easyload Voucher** | |
| Ozow | **Ozow Instant EFT** | mobile number → SMS link → approve; no card details ever |
| Bank EFT | **Instant EFT** — Nedbank / Standard Bank / Absa / FNB / Capitec | bank chooser, one tap |
| Cash send | **Nedbank Cash Send** | send to a mobile number, withdrawn at ATM/till |
| Std Bank | **Standard Bank Instant Money** | |
| Cash out | **Cash out** — Nedbank / Standard Bank | fee + ETA shown **before** confirm |
| Crypto | **Crypto** — USDT (TRC20), BTC | rate, expiry window, no investment language |

Crypto sits as an equal rail in the Load row, beside Ozow and Instant EFT — it is a *payment
method for the platform*, never a product, never an investment pitch. Copy: "Load funds with
crypto" not "buy crypto", and the receipt shows the ZAR equivalent.

### Compliance guardrails (non-negotiable)
- **18+ gate** on betting-brand vouchers; betting brands are grouped under a neutral
  *Sports & betting* heading, never in the hero grid.
- No win/jackpot/lucky language, no slot/cherry imagery, **anywhere** — including ads.
- Responsible-gambling footer line on any screen where betting brands are purchasable.
- WhatsApp merchant uses approved message templates only; **never** asks for PINs, card numbers
  or CVV, and warns users the platform never does.
- Crypto: rate + expiry only, no returns claims.

---

## 7. Voice

Plain, quick, transparent, never hyped. No "lucky", no "jackpot", no "congratulations winners".

- Buttons are verbs: **Load · Buy · Send · Cash out · Search**.
- State the fee and the ETA before the user commits, not after.
- Confirm with a receipt, every time.
- Errors are calm and specific; never blame the user.

---

## 8. Copy — the screens as specified

| now | becomes |
|---|---|
| Load a 1Voucher to add to balance | **1Voucher → balance.** Enter the 1Voucher amount. |
| Enter the amount for your 1Voucher (`R0.00`) | label **1Voucher amount** · placeholder `R0.00` · helper "Min R10. Full value lands in your balance." CTA **Add to balance** |
| Ozow Instant EFT — Phone number for SMS link | **Mobile number for your secure link** · helper "We SMS you an Ozow link to approve the payment." · `SUBMIT` → **Continue** |
| Nedbank Cashout / Std Bank Money | **Cash out** — "Nedbank (Cash Send)" · "Standard Bank (Instant Money)" |
| Location / Destination Location / Departure Date / Total Passengers / Adult 12+ / Children 2–11 / Infants 0–1 / CANCEL / SEARCH | **From / To / Departure date / Passengers** — "Adults (12+)" · "Children (2–11)" · "Infants (0–1)" — **Cancel / Search buses** |
| Merchant Portal — universal voucher redemption | **"One merchant, every voucher — issue, redeem, reconcile."** |

---

## 9. Surfaces

| surface | treatment |
|---|---|
| Web dashboard / landing | base `#1E1E2E`, header `#12121C`, cards `#2A2B3C`, one pink signal per view |
| Android APK | same palette; connect-glyph icon; receipts shareable as text/PNG |
| Merchant Portal | dark console, reference numbers in mono, verified-merchant badge |
| WhatsApp Merchant | catalogue + payment link, receipt returned as formatted text |
| Receipt strip | dashed `#383A4A` perforation, mono lines, status line coloured by money direction |

---

## 10. What to build next (in order)

1. **Merchant Portal + WhatsApp Merchant** — merchants fund the consumer side, and WhatsApp is
   the SA channel where vouchers are actually sold.
2. **Receipt component** — the single highest-leverage brand asset: one component, reused by
   every module, and the shareable moment.
3. **APK listing** — name, icon, screenshots carrying the pink signal.
4. Voucher store grid, with the betting group correctly placed.
