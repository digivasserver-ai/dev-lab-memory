# Live endpoint mapping session — 2026-11-20

**Purpose:** correlate app functions (taps/UI flows) to API endpoints for the Digivas Connect blueprint (Kazang + Flash + Solflare/1Voucher) using a live, owner-driven device session.  
**Internal technical mapping (Rule 13: never expose backends/providers/endpoints to customers).**

## Session & method (VERIFIED)
- **Artifact dir:** `/root/artifacts/mapping-session-20261120T085942Z/`
  - `logcat_full.txt` — `adb logcat -v threadtime -b all` (broad capture, restarted during session)
  - `extract_01.md`, `extract_key_observations.md`
  - `automation-plan-observe-first.md` — observe-first tap automation plan derived from this session
- **Window captured/analyzed:** ~2026-11-20 10:57Z–11:09Z (UTC) plus continued capture.
- **Method:** passive logcat + ActivityManager/WindowManager/process correlation + `device-control` UI snapshots. No MITM/Frida/tcpdump installed; HTTPS request/response bodies generally not visible except where OkHttp logged them.
- **Foreground baseline:** Termux; apps exercised: Kazang/Phoenix, Flash Trader, Solflare. 1Voucher not opened.

## 1) Kazang / Phoenix (`net.kazang.phoenix`, pid 30473) — VERIFIED observed

**Base:** `https://api.kazang.net/apimanager/api_rest/v1/` (POST, JSON, OkHttp). Catalog-driven model: `productMenu` returns products/categories with `method` + params; execution via `POST .../{method}` or fallback `executeProduct` (KNOWN from RE/CLI; not all exercised).

| Time (UTC, ~) | Endpoint | Req | Resp | Latency | Observation |
|---|---|---:|---:|---:|---|
| 11:00:25 / 11:00:42 / 11:00:49 / 11:01:21 | `POST .../v1/authClient` | 411 B | 200 | 417/187/737/528 ms | Login/auth (`AuthActivity` → `MainActivity` flow) |
| 11:00:51 | `POST .../v1/productMenu` | 111 B | 200 | 1495 ms | Catalog/menu fetch (envelope request). Response content (categories/products/methods/param schemas) was logged in capture — high-value mapping evidence |
| 11:04:33 / 11:04:42 / 11:04:51 / 11:05:03 | `POST .../v1/query` | 149 B | 200 | 301/201/266/267 ms | Generic query/lookup (repeated x4) |

**Other observed URLs:** `https://api.kazang.net/general/ads/loginScreen?country=South%20Africa&group=Android%20App`; CDN assets `cdn.kazang.net/logos/*`, `kazang-img.s3.eu-west-1.amazonaws.com/logos/*` (category/product icons).

**`productMenu` evidence highlights (from logged response):** catalog exposes explicit per-product `method` + params, e.g. Load Funds Ozow Instant EFT **id 20066** `method:"requestPaymentURL"`; retailer/EasyPay deposit variants `method:"getEasyPayDepositNumber"` (e.g. 20125–20136 range seen); Bank Deposit subcategory with ABSA **20067**, FNB **20068**, Nedbank **20069**, Standard Bank **20070** all `method:"query"`; plus many account/report/security/QR methods and `methods{...}` param definitions.

**`query` calls (VERIFIED bodies logged):** each request carried session envelope + operator + `method:"query"` + incrementing `request_reference` and `product_id` **20067 → 20068 → 20069 → 20070** (ABSA/FNB/Nedbank/Standard Bank).  
**Mapping:** `POST .../v1/query` with `product_id` = selected Bank Deposit product (catalog method `query`). **Function label NEEDS user confirmation** (likely viewing bank deposit details/info for each bank, ~11:04:33–11:05:03Z).

**Not observed this window (KNOWN, not exercised):** `executeProduct`, `requestPaymentURL`/`requestPaymentURLConfirm` (Ozow 20066), explicit `getBalance` call — consistent with auth/catalog/browse/query only (no vend/load-funds submit).

**State:** Kazang CLI/session **NEEDS_AUTH** (response_code 8), `/root/.config/kazang/creds.env` absent; re-auth owner-gated (`/root/kazang_reauth.sh`). In-app session state is separate from CLI.

## 2) Flash Trader (`com.flash.flashtrader`, pid 7643) — activities VERIFIED, endpoints NOT observed

**Observed flow/components:**
- ~10:57:53Z task/window activity; 11:01:59Z `SplashActivity` → `HomeActivity` (process start), WebView sandbox started.
- Activities exercised (cmp): `HomeActivity`, `features.product.productpurchase.view.ProductPurchaseActivity` (x4: ~11:02:06/10/23/33Z), `features.product.keypadpurchase.view.KeyPadPurchaseActivity` (~11:02:15Z), `features.product.grant.view.GrantActivity` (~11:02:29Z), `features.product.redemptions.view.RedemptionsActivity` (in recents/cmp), `common.activity.custominput.CustomKeyboardInputActivity`.

**Network evidence in logcat:** **0 matches** for Flash API hosts/paths (`rb-api-gateway`, `rb-auth-gateway`, `onegateway`, `/cms/1.0`, `/trader/`, `sims.flash`, `flash.co.za`, `flash-group`, `dtmb`); no HTTP/URL/auth/token strings in pid 7643 logs (~4215 lines). HTTPS traffic not surfaced — **operation-level endpoints not confirmable from this capture**.

**Function → (inferred) base mapping (INFERRED, ops TBD; function labels NEEDS user input):**

| Activity/screen | Likely function (needs label) | Likely API base (INFERRED) |
|---|---|---|
| `HomeActivity` | Home/dashboard/catalog entry | `https://rb-api-gateway.flash.co.za/cms/1.0/api` + bundled `cms_build.json` (PARTIAL) |
| `ProductPurchaseActivity` (x4) | Product purchase flow (category/product TBD) | `https://rb-api-gateway.flash.co.za/trader/onegateway-nfa/1.0/api` (base, ops TBD) |
| `KeyPadPurchaseActivity` | Keypad/amount-entry purchase (TBD) | `.../trader/onegateway-nfa/1.0/api` (base, ops TBD) |
| `GrantActivity` | Grant/benefit flow (TBD) | `.../trader/onegateway-nfa/1.0/api` and/or cms (TBD) |
| `RedemptionsActivity` | Redemptions (TBD) | `.../trader/onegateway-nfa/1.0/api` (base, ops TBD) |
| (if reached) auth | Login/session | `https://rb-auth-gateway.flash.co.za` (DISCOVERED base, ops TBD) |

Known bases (static RE, VERIFIED): auth `https://rb-auth-gateway.flash.co.za`, CMS `https://rb-api-gateway.flash.co.za/cms/1.0/api`, trader/onegateway-nfa `https://rb-api-gateway.flash.co.za/trader/onegateway-nfa/1.0/api`, SIMS `https://sims.flash.co.za/` (`simsqa`), internal `https://api.flash-internal.flash-group.com:443/dtmb`. See `/root/artifacts/flash/{BLUEPRINT-MAPPING.md,FINDINGS.md,symbols.json}`, `flash_mcp.py`/`/root/bin/flash`.

## 3) Solflare (`com.solflare.mobile`, pid 19460) — domain observed, flow NEEDS_CONFIRMATION

- **11:06:21Z** process start `MainActivity`; **~11:06:22Z, 11:09:25–11:09:27Z** foreground, Flutter `WebViewPlatformView` activity, WebView sandbox started.
- **Observed URL:** `https://buy.onramper.com/` (fiat-to-crypto onramp aggregator). Relevant candidate for blueprint “Buy Crypto (SOL/USDT/USDC) — pay with 1Voucher (min R150, max R5000)” but **payment method/path (1Voucher) and exact in-app flow NEEDS_CONFIRMATION/NEEDS_LABEL** (what screen/action at ~11:06/11:09Z?).
- No direct OkHttp-style API request lines for Solflare visible in logcat; endpoint details not extractable without MITM/instrumentation.

## 4) 1Voucher (`onevoucher.flash.com.a1voucher`)
- **No evidence captured** this session (no process/activity/foreground/URL). Functions/endpoint mapping TBD (UI-drivable via device-control when exercised).

## 5) Consolidated function → app → endpoint/API

| Function (blueprint) | App / evidence | Observed endpoint/API | Mapped endpoint/base (status) |
|---|---|---|---|
| Auth/login | Kazang `AuthActivity` | `POST .../v1/authClient` (200 x4) | VERIFIED observed |
| Catalog/menu load | Kazang post-auth | `POST .../v1/productMenu` (200), methods/products logged | VERIFIED observed (catalog-driven) |
| Bank deposit lookup/info (label to confirm) | Kazang ~11:04Z, product_ids 20067–20070 (ABSA/FNB/Nedbank/Std Bank), method `query` | `POST .../v1/query` (200 x4) | VERIFIED observed endpoint+params; function NEEDS_LABEL |
| Login screen content | Kazang login | `GET .../general/ads/loginScreen` | VERIFIED observed |
| Vend/execute (generic) | not exercised | — | `POST .../v1/{method}` or `executeProduct` (KNOWN) |
| Load funds Ozow 20066 | not exercised | — | `requestPaymentURL` → `requestPaymentURLConfirm` (KNOWN) |
| Flash home/catalog | `HomeActivity` | none in logcat | cms base + bundled catalog (PARTIAL/INFERRED) |
| Flash product/keypad/grant/redemptions | respective activities | none in logcat | trader/onegateway-nfa (and/or cms/auth) base INFERRED, ops TBD, NEEDS_LABEL |
| Buy crypto (onramp) | Solflare + WebView | `https://buy.onramper.com/` | OBSERVED domain; path/payment NEEDS_CONFIRMATION |
| 1Voucher wallet ops | not exercised | — | NO DATA |

## 6) Automation note (from same session)
User performed flows via mouse/taps → automatable in principle. Observe-first plan saved at `/root/artifacts/mapping-session-20261120T085942Z/automation-plan-observe-first.md` (generic snapshot→locate→tap→verify loop; concrete Kazang Bank Deposit `query` example; act/auth/transact gates). Capabilities: `device-control` MCP (`ui_snapshot/tap/type/wake/launch_app`, act-gated) + `/root/adb_main.sh`. No credential/OTP automation; no spend/vend without gating.

## 7) Gaps & next steps
- **Label needed:** Kazang `query` function (~11:04:33–11:05:03Z) confirmation; Flash `ProductPurchaseActivity` x4 / `KeyPadPurchaseActivity` / `GrantActivity` / `RedemptionsActivity` product-category mapping; Solflare ~11:06/11:09Z screen/action.
- **Kazang:** re-auth (`/root/kazang_reauth.sh`, owner-gated) to refresh live `productMenu` and resolve per-product `method`/params; exercise/observe vend (`executeProduct`/`{method}`), `getBalance`, Ozow load-funds steps (step 2 gated).
- **Flash:** operation-level paths/methods/schemas require deeper jadx/call-site correlation per labeled flow and/or approved dynamic capture/MITM (not installed). Mine `/root/artifacts/flash/re/jadx/` + `symbols.json` against labeled activities.
- **Solflare/1Voucher:** label flows; confirm 1Voucher payment path in onramper; capture 1Voucher app.
- **Persist:** commit via memory sync/savepoint to push wiki to GitHub+GitLab mirrors with parity.
