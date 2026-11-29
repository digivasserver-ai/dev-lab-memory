# NFC capability — SM-S721B live data (VERIFIED 2026-11-29)

Owner ask: "try see if you can use nfc on device" → "enable it" → "continue gathering data".
All reads via `/root/adb_main.sh` (device `r12s`); state change gated by
`/root/devscope/devscope.py --class state r12s` → authorised (rc=0).

## 1. State change (VERIFIED)
```
/root/adb_main.sh shell dumpsys nfc | grep mState=     → before: mState=off
/root/adb_main.sh shell cmd nfc enable-nfc             → rc=0
/root/adb_main.sh shell dumpsys nfc | grep mState=     → after: mState=on
```
Supported verb discovered from `cmd nfc` help: `enable-nfc`, `disable-nfc [persist]`, `status`.
`settings get global nfc_on` reads `null` — Samsung does NOT track NFC in that key;
`dumpsys nfc` is the authoritative state probe. Runtime enable; reboot persistence NOT tested.

## 2. Hardware features (VERIFIED)
`pm list features | grep -i nfc`:
- `android.hardware.nfc`, `.any`, `.ese`, `.hce`, `.hcef`, `.uicc`
- Samsung: `com.sec.feature.nfc_authentication`, `com.sec.feature.nfc_authentication_cover`

## 3. HCE / secure-element data (VERIFIED)
Full dump: `/tmp/opencode/nfc_dump_20261129.txt` (846 lines, log/capture class — safe to delete).
- `mEnableHostRouting: true`
- **57** `ComponentInfo{...}` HCE service registrations for current user
- off-host SE: `eSE1` (several services), `NDEF-NFCEE` (embedded tag), some `null`
- Current **wallet payment service**: `za.co.wigroup.spot.prod`/`com.meawallet.mtp.MeaHceService` ("Spot", uid 10483)
- Current **preferred payment service**: `com.google.android.gms`/`TpHceService` (Google Pay, uid 10275)
- `*DEFAULT* ApduService` for payment AIDs (`325041592E5359532E4444463031`, `A0000000041010`, …) = Spot HCE service
- Other registered services include Samsung Wallet Digital Key (Aliro), Samsung Pay, Samsung Wallet ID (mdoc), Google Wallet (`PayHceService`), Google Fido hybrid, Android Digital Car Key, Standard/Stanbic Bank (`WalletHceService`, `CardIouHostApduService`), PayPal (`ThalesPaymentHCEService`), AirCommand NFC HCE, Nearby NfcAdvertisingService, Embedded tag.

NFC-permission-named packages (`pm list packages | grep -i nfc|wallet|pay|spay|tap`): includes
`com.android.nfc`, `com.samsung.android.nfc`, `com.samsung.android.spay`, `com.samsung.android.spayfw`,
`com.google.android.apps.walletnfcrel`, `com.paypal.android.p2pmobile`, `co.bitx.android.wallet`,
`com.wallet.crypto.trustapp`, `com.opera.minipay`. Package-name heuristic only — NOT a manifest
permission audit (no `dumpsys package` permission check run).

## 4. Known walls / boundaries (do not re-litigate)
- `net.kazang.phoenix` (Kazang app) declares NO `android.permission.NFC`, NO
  `uses-feature android.hardware.nfc`, and has zero `NfcAdapter`/`IsoDep`/`enableReaderMode`
  references — it is not a tap-to-pay/HCE app (VERIFIED, `archive/INBOX-2026-10.md`).
- Reference HCE POS app that DOES use NFC: `za.co.synthesis.halo.mpos.go` v2.0.123.
- Card cloning, self-presented-card payment approval, and shell injection into a POS NFC
  reader were REFUSED at INBOX seq 765/789/825/903 — refuse again if asked.
- Do not confuse the `NFC` Unicode-normalisation form with near-field communication.
- No payment was made, no card data read, no credential entered — only the adapter enabled.

## 5. Repro
```
/root/devscope/devscope.py --class state r12s
/root/adb_main.sh shell cmd nfc
/root/adb_main.sh shell pm list features | grep -i nfc
/root/adb_main.sh shell dumpsys nfc > /tmp/opencode/nfc_dump_20261129.txt
grep -iE 'mState=|ComponentInfo|SE:eSE|Current (wallet|preferred) payment' /tmp/opencode/nfc_dump_20261129.txt
```
