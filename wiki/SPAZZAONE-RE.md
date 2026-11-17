# SpazaOne (`com.tsepo.pasella`) — RE station report

Third-party app the owner downloaded from Play Store (ZA "spaza shop" POS/WhatsApp
ordering app) and asked to run through the RE station on 2026-11-17. Purpose:
understand what it is and assess a possible **AI integration / collaboration**.
Full artifacts + raw triage: `/root/artifacts/spazaone/re/` (outside the memory repo).
**No secret values appear in this document — shapes and locations only.**

## Identity (VERIFIED 2026-11-17)
- Pulled from the lab phone: `pm path com.tsepo.pasella` → base + 3 splits
  (`arm64_v8a`, `en`, `xxhdpi`). Base 20 MB, SHA-256
  `95aa5dd2f80d3ff4f308253c2df433c375a31a69f8c14367b91d8d7cb8a3586d`.
- `aapt2 dump badging`: v6.0.3 / vc125, label "SpazaOne", compile/targetSdk 36.
- `apksigner verify`: signed **V3.0** by Google Play app-signing key
  (`CN=Android, O=Google Inc.`) + APK Source Stamp — a Play-published release,
  consistent with "just released on the market".

## Architecture (VERIFIED)
- **Flutter** app: single `MainActivity`, `flutter_assets/`, 15 MB Dart AOT
  `lib/arm64-v8a/libapp.so`. Product logic is in Dart; jadx decompiles only the
  thin Android host (`com.tsepo.pasella.R`, `MainActivity`) + plugins (12,163
  Java files total).
- Backend stack: **Firebase** (Auth/FCM/App Check/Play Integrity/Sessions/
  Analytics), **PostHog**, **Smartlook** session replay, **Tawk.to** support chat,
  **Twilio** SMS, Google/Apple **Billing**. Own hosts in AOT strings:
  `spazaone.com`, `wa.me`, `tawk.to/chat/661f...`; plus `Ozow (Instant EFT)`,
  `spazaone.analytics.shop.v1`.
- Product surface (Play Store copy + strings): barcode → basket → sale, customer
  book import, stock/restock, sales history, orders paid/pending/collected,
  part-payments, Pay Later, payment links, WhatsApp shop link, multi-shop/team.

## Security observation — bundled secrets (VERIFIED, values withheld)
- `assets/flutter_assets/.env` ships a **Twilio SID + Auth Token + number**,
  Firebase API keys (Android/iOS/Web/macOS), PostHog key/host, Smartlook key.
  A Twilio Auth Token in a downloadable APK is a real extracted credential.
- Owner directed to preserve the values in case needed: stored at
  `/root/.config/secrets/spazaone-flutter-env.env` (chmod 600, **outside** git;
  chmod is not enforced in this proot — F-015). No secret string in tracked files
  (`git grep` VERIFIED clean). Do not use or publish these values.
- Raise privately/constructively with the vendor if ever contacted; never as leverage.

## AI integration — NONE today (VERIFIED)
- Dart AOT strings: 0 hits for `openai|gemini|anthropic|chatbot|ai_`; the `llm`
  hits are substring noise (`ScrollMetrics`, `pollMessageStatus`). Decompiled app
  package has no AI classes. Nearest features: ML Kit discovery, Tawk.to human
  chat, deterministic reminders/Pay Later.

## Collaboration assessment (honest)
- The owner has been trying to build this product since June; it has now shipped.
- Best opening is **AI as a differentiator, not a rebuild**: their app owns the
  merchant workflow; the lab owns a working WhatsApp bridge + `sales-rep` mode
  (on-topic/no-leak rails) that drafts order replies and hands confirmed orders
  back. Pitch as a partner/plugin integration into their WhatsApp shop link.
- Bring: this RE (architecture, no AI, responsible secret finding) + a live demo
  of the sales-rep mode. Do not approach with decompiled code or secrets as leverage.
- Public contact points (Play Store): Tsepo Ntsaba — tsepo.ntsaba@thedelta.io,
  +27 64 837 0009, spazaone.com. **Outward contact is a user gate — nobody was contacted.**

## Evidence / tags
- VERIFIED: `pm path`, `aapt2 dump badging`, `apksigner verify --print-certs`,
  `/root/re_apk.sh` (`triage.txt`, 718 lines), jadx (rc=3, 12,163 java),
  `strings libapp.so`, SHA-256, `git grep` for secret strings.
- RECORDED: Play Store public description via webfetch 2026-11-17.
- POLICY: secret values never in reports/git; outward contact needs owner's go.
