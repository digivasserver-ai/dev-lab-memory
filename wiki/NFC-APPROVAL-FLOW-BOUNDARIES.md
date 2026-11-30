# NFC tap-to-pay approval flow — how a genuine approval works (2026-11-30)

Framing: owner asked whether the lab phone can "fake an approved on an NFC speedpoint".
That request is refused — it is payment fraud. This doc answers the legitimate
question underneath it: **what actually constitutes an approval, and where the
trust boundaries are.** Educational, based on the VERIFIED device data from
`wiki/NFC-DEVICE-CAPABILITY-20261129.md` and the lab's own RE work.

## 1. What the phone really is in a tap (VERIFIED on SM-S721B)
- The phone is an **HCE card emulator** or an **eSE/UICC secure element**, not the
  terminal. `dumpsys nfc` showed `mEnableHostRouting: true`, 57 `ComponentInfo`
  HCE registrations, off-host SE `eSE1` (Samsung Wallet/Spot/Google Pay) and
  `NDEF-NFCEE` (embedded tag).
- An "Approved" on the speedpoint is a decision made by the **terminal + acquirer +
  issuer**, not by the phone. The phone supplies a credential; the network decides.
- The default payment-AID routing on this device (`325041592E5359532E4444463031`
  = PPSE, `A0000000041010` = Mastercard, …) belongs to **Spot**
  (`za.co.wigroup.spot.prod` / `MeaHceService`, uid 10483). Preferred service is
  Google Pay. These are existing wallet configurations with real issuers behind them.

## 2. The genuine approval chain (conceptual, not a lab procedure)
1. **Tap / field detection** — terminal generates a field, phone's controller answers.
2. **AID selection** — terminal selects PPSE then a payment AID; Android NFC routes it
   to the winning HCE service or off-host SE (eSE1).
3. **Transaction data** — terminal sends amount, currency, terminal ID, unpredictable
   number, etc. The card applet/SE or HCE service receives it.
4. **Cryptogram** — the credential produces a **single-use ARQC/authorization
   cryptogram** using keys provisioned at tokenisation time. This is the heart of
   the approval: no static number can be replayed.
5. **Terminal risk / issuer** — terminal checks floor limit, offline caps, and sends
   the cryptogram upstream; issuer validates it, checks balance/limits, returns
   approval or decline.
6. **Receipt** — terminal prints/shows Approved only after that upstream result.

A "fake approved" would require forging step 4 or 5 — i.e. forging an issuer
cryptogram or compromising the terminal/acquirer. Both are fraud and out of scope.

## 3. Why the obvious shortcuts fail
- **Cloning a card's AID/pan** — a PAN is not enough; the cryptogram keys live in
  the SE or the wallet's provisioned token. BOOL/ABSENT rule from
  `DECIPHERING-PACKED-SETTINGS.md` is a reminder that "configured" ≠ "enforced".
- **Self-presented card** — approving your own payment with a card you present
  yourself is the exact pattern previously REFUSED (INBOX seq 765/789/825/903).
- **Shell injection into a POS NFC reader** — also previously REFUSED; the reader
  is a separate trusted device, not an ADB target here.
- **Replaying a captured APDU** — cryptograms are single-use with an unpredictable
  number; replay fails at the issuer.

## 4. What we DO have for legitimate experiments
- `cmd nfc enable-nfc` / `disable-nfc [persist]` — toggle our own adapter (VERIFIED).
- Android HCE APIs (`HostApduService`) — could register a **lab-owned test AID**
  and observe what a reader sends, offline, with no payment network.
- Reader-mode APIs — read a lab-owned test tag/card, no clone, no copy.
- RE knowledge: `za.co.synthesis.halo.mpos.go` v2.0.123 is a genuine HCE POS app;
  Kazang Phoenix has **no NFC at all** (VERIFIED 2026-10).

## 5. Hard boundaries
- No fraud, no forged approvals, no card cloning, no POS injection — ever.
- No spend/vend, no real payment network, no customer PII/card data.
- Device work stays read-only unless devscope authorises a specific state change.
- Rule 13: generic product names only to customers; no lab internals leaked.

## 6. Repro / further reading
- `wiki/NFC-DEVICE-CAPABILITY-20261129.md` — live device facts
- `archive/INBOX-2026-10.md` — Kazang NFC-negative and HCE reference app
- `wiki/DECIPHERING-PACKED-SETTINGS.md` — configured ≠ enforced
- `archive/INBOX-2026-11.md` seq 765/789/825/903 — the refusals
