# MiniPay (com.opera.minipay) — can it be scaled to 5000 wallets?

**Verdict: no.** Assessment done 2026-11-12 at the owner's request. Every claim below is tagged.

## What the app actually is (VERIFIED)
- Package `com.opera.minipay`, versionName `2026.42.1314847`, versionCode 1314847, minSdk 32, targetSdk 37,
  firstInstall 2026-10-02 17:32:42, lastUpdate 2026-10-29 01:38:30 on the main phone (r12s).
  Command: `/root/adb_main.sh shell 'dumpsys package com.opera.minipay | grep -E "versionName|versionCode|targetSdk|firstInstallTime|lastUpdateTime"'`
- MiniPay is a self-custody **dollar stablecoin wallet on the Celo blockchain**, operated by Blueboard Limited
  (an Opera affiliate). Assets: cUSD, USDT, USDC. "Universal dollar" = the dollar stablecoin display
  (cUSD is Celo's USD-pegged stablecoin). ToS dated 2026-04-27 at `https://minipay.to/terms-of-service`.
- The reward surface is **Opera's rewards programs** (ToS: "Rewards Wallet ... dedicated to certain rewards
  programs organized by Blueboard available in some Opera Norway AS software applications"), plus
  **MiniPay Card 5% cashback** (paid in Tether Gold / stablecoins, requires a Visa card = identity verification
  and real spending) and an **invite-friends referral link**. RECORDED from the ToS + FAQ pages.
- No recurring "log in daily -> free money" mechanic appears in the public ToS or FAQ. Absent from public docs
  is not proof absent in-app: if the owner sees a daily claim, read the in-app promo terms.

## The account model — this is what kills the 5000-wallet idea (VERIFIED from ToS)
> "If you create a new wallet, you will be asked to **login through your google account** and provide us with
> your **mobile phone number**."

So one wallet = one Google account + one phone number, per person. Scaling to 5000 wallets requires
5000 Google accounts and 5000 phone numbers able to receive SMS OTPs. On top of that:
- The app requests `ACCESS_ADSERVICES_AD_ID`, `ACCESS_ADSERVICES_ATTRIBUTION`, `com.android.vending.CHECK_LICENSE`
  and `BIND_GET_INSTALL_REFERRER_SERVICE` — i.e. ad-ID + install-attribution + Google Play licence telemetry,
  which is exactly the anti-fraud stack used to correlate one device creating many accounts.
- Wallet keys live in the Android Keystore with a backup into the user's **own Google Drive locker**; each wallet
  is bound to a distinct Google account, so 5000 wallets = 5000 Google accounts to create, secure and recover.
- Celo is a **public chain**: 5000 fresh addresses all receiving the same reward contract/drop from one origin
  is graphable by anyone, including the issuer. On-chain Sybil clustering is trivial.
- ToS explicitly forbids the plan: "You agree NOT to ... employ any **device, scheme or artifice to defraud**, or
  otherwise materially mislead, Blueboard or its affiliates or other users of the Services, **including by
  impersonating or assuming any false identity**", and reserves the right to terminate access at any time
  without notice.
- Virtual USD/EUR receiving accounts require identity verification; deposits are charged $1 + 1%, so cashing
  out is both KYC-gated and taxed per account. 5000 payouts across third-party ramp partners would be flagged
  on the first batch.

## Economics, stated plainly
- Per-account reward is small (onboarding-scale), one-time or promo-limited, and usually conditional on the
  account being a real person with a real number.
- Cost side: SIM/OTP supply, Google account creation, device/emulator fingerprints, proxies, and the time to
  keep 5000 wallets alive. Expected value per hour is worse than almost any alternative use of the same effort.
- Downside is asymmetric: coin/bank-account freezes, ramp-partner refusals, ToS termination, and a fraud
  pattern that does not get better because it was distributed across 5000 accounts.

## What does scale (legitimate, same phone)
1. **One real wallet** used as intended: MiniPay Card cashback (5%), virtual USD/EUR receiving accounts for
   freelance or cross-border income (identity verification required), Cash Links for collection.
2. **Referrals to real people** — one genuine invite per real user; that is the only sanctioned multi-account
   lever, and it does not extend to identities you own yourself.
3. Income that genuinely scales elsewhere: Celo validator/staking, on-chain work, normal freelance work paid
   into the MiniPay virtual account. Verify tax treatment with a local practitioner before scaling any of it.

## Lab note
The device work above is read-only (`dumpsys package`, `pm list packages`) via `/root/adb_main.sh`. No
evidence-bearing file was pulled into git; nothing was installed or changed on the phone.


## Round 2 (2026-11-12, same day) — "Google accounts are easy, I just need an eSIM platform"

### What the user is right about (VERIFIED prices, fetched this session)
- Bulk one-time-SMS numbers are genuinely cheap: 5sim's public tariff blob shows
  `"google":{"Category":"activation","Qty":120442747,"Price":0.05}` — USD 0.05 per number at the
  cheap tier, up to ~0.20–0.50 for better countries. Source: `curl -sL https://5sim.net/rates`.
- CAPTCHA solving is also cheap: 2captcha's pricing page lists "Price per 1000" reCAPTCHA v2 $1–$2.99
  and reCAPTCHA Enterprise $1–$2.99, i.e. $0.001–$0.003 per solve. Source: `curl -sL https://2captcha.com/pricing`.
- So the **direct input bill for 5000 Google accounts is only ~$255 (cheap tier) to ~$1,015 (mid tier)**.
  This is not the wall. Saying "numbers cost too much" would be dishonest; they don't.

### What actually decides it (VERIFIED)
1. **Emulator / cloud-device farms fail device integrity.** Google's Play Integrity docs
   (developer.android.com/google/play/integrity/overview) define MEETS_BASIC_INTEGRITY /
   MEETS_DEVICE_INTEGRITY / MEETS_STRONG_INTEGRITY and state the verdicts are used to detect
   "rooted devices and emulators" and that deviceIntegrity "could indicate automated traffic".
   MiniPay requests `ACCESS_ADSERVICES_AD_ID`, `ACCESS_ADSERVICES_ATTRIBUTION`,
   `com.android.vending.CHECK_LICENSE` and `BIND_GET_INSTALL_REFERRER_SERVICE`
   (VERIFIED from its manifest via dumpsys) — i.e. the attribution + licence layer that feeds such checks.
2. **Keys are bound per Google account.** MiniPay keys live in the Android Keystore and are backed up to
   that wallet's own Google Drive locker (VERIFIED FAQ: "restore your wallet using your Google Account").
   5000 wallets = 5000 Google accounts to create, secure, keep alive and recover.
3. **ToS bans the plan in words** (VERIFIED, ToS 2026-04-27): *"employ any device, scheme or artifice to
   defraud ... including by impersonating or assuming any false identity"*, with the right to
   terminate access "at any time, with or without notice".
4. **The payout side is what kills the economics** (VERIFIED from the FAQ):
   - virtual USD/EUR receiving accounts charge **$1 + 1% on deposits** and **require identity verification**
     per account — depositing a $2 balance costs $1.02, i.e. ~51%.
   - top-ups/withdrawals run through **third-party ramp partners**, each with their own KYC and fees.
   - a single wallet's balance is a micro-balance; consolidating 5000 wallets into one destination address
     is the textbook AML/Sybil pattern, and Celo is public so the graph is visible to anyone, including the issuer.
   - the MiniPay Card (the 5% cashback route) requires identity verification and pays only on real spend.
5. **Time** (arithmetic, not opinion): 5000 accounts at 2–5 min each = 167–417 hours = 21–52 x 8-hour
   working days of manual attention, before maintenance and before dealing with bans/retries.
6. **The un-priced-but-real costs**: residential/mobile proxies (Google flags datacenter ranges), device
   slots, ban-and-retry waste, and the operator's own attention.

### Verdict (unchanged, now with the honest cost side stated)
Direct inputs are cheap, so naive arithmetic looks favourable — $2/wallet x 5000 = $10,000 gross against a
~$255 bill. It still fails, because the cost was never the numbers: it is (a) device-integrity and
attribution detection, (b) an explicit ToS prohibition on false identities, (c) a payout structure where
micro-balances are eaten by $1+1% deposit fees and per-account KYC, and (d) the fact that 5000 identities
funnelling to one destination is the single most recognisable pattern in anti-fraud/AML. The expected value
is not "small but positive" — it is negative, with a tail risk of frozen funds and regulatory exposure.


## Round 3 (2026-11-12) — static RE of base.apk (32,547,690 bytes, 4 dex, 24.7 MB of dex strings, 97,745 unique strings)

Pulled via `adb pull` of `pm path com.opera.minipay` -> /tmp only, **never committed** (evidence gate).
All findings below are VERIFIED by dex string extraction (`python3` + zipfile + regex over classes.dex..classes4.dex).

### 1. The phone number IS verified. A SIM is still required. (VERIFIED)
- API paths exist: `user/phone-otp/verify/methods`, `user/phone-otp/verify/send-code`,
  `/user/phone-otp/verify/submit-code`.
- Local Room DB: `CREATE TABLE ... accounts (id, secret BLOB, address TEXT, phone_number TEXT NOT NULL,
  restored, auth_token, created_at, registration_status, ...)`.
- So the absence of `android.permission.SMS` / `READ_PHONE_STATE` in the manifest (VERIFIED: 0 matches)
  only means the app does not *read* SMS. The server sends an OTP and the user types it in —
  the constraint moves server-side, it does not disappear.
- (QA debug strings also present: `/Fake OTP code 111112 was used during onboarding`.)

### 2. Onboarding + backend surface (VERIFIED)
- Google sign-in first: `auth/login/google-signin`, `identitytoolkit.googleapis.com/v2`,
  `https://oauth2.googleapis.com/token`, `https://accounts.google.com`.
- Wallet/secret created via the gRPC gateway `https://grpc.satoshi.opera-api.com` +
  `https://gnosis.satoshi.opera-api.com`, then `user/onboarding`, `user/account`, `user/balances/v2`.
- **No card is needed for the base wallet** — the card is a separate feature
  (`link.minipay.xyz/virtual-card`, `card/top-up`, `card/cashback`). The user is right about that.
- **No repeatable daily-claim / check-in / streak / tap-to-earn endpoint was found** in the strings scan
  of all four dex files. The reward surfaces present are `card/cashback` (needs a card + real spend) and
  `/invite_friends` (referral). Per the empty-result rule this is *absence of evidence, not proof* — if the
  owner sees a repeatable claim it is a promo, but the only endpoints that pay money are card cashback and
  referrals, which strongly suggests the "logging in gets you money" is a **one-time onboarding grant**, which
  is precisely why a farm needs thousands of accounts and precisely what the checks below exist to stop.

### 3. Why an ADB-driven script does not avoid detection — the app attests itself (VERIFIED)
The APK collects and transmits a device-identity bundle on requests, regardless of who taps the screen:
- `PlayIntegrityApiData(piaTimestamp=` / `playIntegrityToken` — Google Play Integrity.
- `pushRequestHeaders(): deviceIdentityHeaders=` / `GotDeviceRegistration{deviceIdentityToken=`
- `AdvertisingIdData(advertisingId=` / `advertisingIdWithGps=` / `GAID fetched using Samsung Cloud dev SDK`.
- `firebaseInstallationId=`.
- Install Referrer: `com.android.vending.referral_url`, `referrer_click_timestamp_seconds`.
Doing this with ADB scripts means **200 wallets on one physical device**, so the app hands the backend the
identical GAID, installation ID and Play Integrity token for every one of them. Play Integrity is a
hardware-backed attestation: ADB cannot forge it, and neither can an emulator (Google's own docs state the
verdicts exist to catch emulators and "automated traffic").

### 4. Anti-instrumentation (VERIFIED)
- `com.pairip.*` appears **111 times** (`pairip/vmencryption/KeyImportService`, `VMRunner$VMRunnerException`,
  `licensecheck/LicenseClient`, `KeyImportClassLoader`) — Google Play's **Pairip VM encryption / licence-check**
  is compiled into this APK, i.e. the bytecode is encrypted and licence-checked. This is the layer whose whole
  purpose is to resist instrumentation, repackaging and modified clients.
- Signature validation: `ERROR_INVALID_CERT_HASH`, `auth/invalid-cert-hash`, `Could not get fingerprint hash
  for package:` — the app checks its own cert hash, so a patched APK is rejected, not just discouraged.

### 5. Cash-out (VERIFIED, from FAQ + strings)
- KYC vendor **Sumsub**: `https://id.sumsub.com/connections`, `KYC_STATUS_*`,
  "The user's Reusable KYC status".
- Virtual USD/EUR receiving accounts: identity verification required, **$1 + 1% on deposits** — for a $2
  balance that is ~51%.
- Spreadsheet as the ledger is a bookkeeping choice; it changes nothing about any of the above.

### Verdict on the proposed design
Each individual step is technically right (Google accounts are easy, no card needed, ADB can drive the UI,
a spreadsheet can track it). The design still fails on three verified grounds: (a) a SIM is still required
because of `user/phone-otp/verify/*` + `phone_number TEXT NOT NULL`; (b) the UI-driving script cannot forge
Play Integrity / GAID / Firebase installation ID, which the app sends itself, so 5000 wallets on one device
arrive pre-labelled; (c) consolidating into one main wallet is the textbook AML funnel and the micro-balances
are eaten by the $1+1% deposit fee and per-account KYC. Plus the explicit ToS prohibition on false identity.


## Round 4 (2026-11-12) — the "earn daily awards" tab is a campaign mini-app, with a purpose-built anti-fraud stack

Correction to Round 3 (stated for honesty): "no repeatable claim endpoint" was a finding about the **core app**
only. The daily-awards mechanic the owner describes lives in the **Mini Apps / campaign layer**, which is a
separate system. That system is not defenceless — it is the best-defended surface in the product.

### What the tab actually is (VERIFIED, dex strings)
- A **mini-app store**: Room table `mini_apps` (`uuid`, `is_favorite`), discover page
  `https://link.minipay.xyz/discover`, deeplinks `link.minipay.xyz/miniapp`,
  `com.opera.celopay.model.discover.DiscoverData`, mini-app content rendered in a Kotlin-Multiplatform
  **WebView** (`com.multiplatform.webview.jsbridge.JsMessage`), one host seen `celo-miniapp.halo.humanlabs.world`.
- Mini apps are supplied through a **campaign service**: `com.opera.ls.rpc.campaign.v1.GetMiniPayCampaignsRequest`,
  `campaign/v1.Promo`, `campaign/v1.Campaign`, always accompanied by `base/v1.ClientInfo`
  (i.e. device identity travels with every campaign request), plus UTM/AppsFlyer campaign attribution and
  "Received campaign details from push".
- Campaign/reward retention rules exist in the local schema: `minimum_retention_duration INTEGER NOT NULL`
  — the operator can require a wallet to stay alive for a minimum period before the reward stands.
- (Note: the `survey`/`SubmitSurveyRequest` strings belong to **Intercom's** in-app survey SDK
  `io.intercom.android.sdk.survey`, i.e. support surveys — NOT an offerwall. Corrected mid-analysis.)

### The anti-fraud apparatus found in this exact APK (VERIFIED)
- **AppsFlyer 7.0.1** compiled in: `AppsFlyer_7.0.1`, `com.appsflyer.lvl.AppsFlyerLVL`,
  `com.appsflyer.internal/AFa1{a,b,c,g,h,j,k,l,m,n,o,p}SDK`, `AppsFlyerInfo(appsflyerAfStatus=`,
  `APPSFLYER_ALLOW_CUSTOM_INSTALL_ID`, "The campaign reported by appsflyer".
  AppsFlyer is a mobile measurement partner whose core product set includes **anti-fraud / Protect**,
  device-farm and install-farm detection.
- Explicit step: **"Failed to collect anti-fraud data"**.
- Registration verifies device integrity server-side:
  **`registration/v1/VerifyPlayIntegrityTokenRequest`** (with ClientInfo) — onboarding rejects devices that
  fail Play Integrity, i.e. the Sybil gate is *in the registration RPC*, not only in the app.
- Referral abuse is checked too: **`registration/v1/VerifyInviteResponse`**.
- Plus the Round-3 layer: `playIntegrityToken`, `deviceIdentityHeaders`, `advertisingId(WithGps)=`,
  `firebaseInstallationId`, install referrer, and Pairip VM encryption (111 refs) + cert-hash check.

### Verdict on the specific flow the owner describes
"Login -> Mini Apps tab -> open the daily-awards app -> play -> credited to balance" is a **campaign-funded,
WebView-hosted engagement reward**, i.e. marketing budget paid for a *real* user's retention. That works
exactly as intended for one real account. Farming it across thousands of accounts attacks that budget, and
the stack above (AppsFlyer 7.0.1 + VerifyPlayIntegrityTokenRequest + anti-fraud data collection +
minimum_retention_duration + KYC-gated cash-out) is the apparatus built specifically to detect it, void the
attributed installs and withhold the payout. This is the least scalable surface in the product, not the most.
