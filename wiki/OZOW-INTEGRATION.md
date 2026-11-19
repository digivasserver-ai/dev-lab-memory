# Ozow Payment Integration — guide & reference

**Built**: 2026-11-19 | **Source**: Ozow Hub (https://hub.ozow.com/) + lab Kazang CLI experience
**Purpose**: Reference for integrating Ozow payments into Digivas Connect — both the existing Kazang load-funds flow (product 20066) and standalone Ozow payment requests.

---

## 1. How Ozow works

### Core concept
Ozow is a payment infrastructure layer connecting merchants to multiple payment methods and banking rails. Instead of building separate integrations for each bank, you integrate with Ozow to gain access to the full suite of Ozow payment products.

### Two directions of money movement

| Direction | Who initiates | Also called | APIs |
|-----------|--------------|-------------|------|
| **Money in** | Customer pays you | Pay-ins | One API (current), Payments API (deprecated) |
| **Money out** | You send funds to recipient | Payouts | Payouts API |

### Key principle: payment methods are account-enabled, not code-enabled
Pay by Bank is enabled by default. Other methods (card, PayShap, voucher, BNPL, crypto) are enabled by Ozow on your account, then appear on the payment page automatically — no new integration, no new endpoint, nothing to ship.

### Core payment flow (money in)
```
Customer reaches checkout
  → Your system creates payment request (POST to Ozow)
  → Ozow returns payment URL
  → Your system sends customer to Ozow payment page
  → Customer completes payment
  → Ozow notifies your webhook of outcome
  → Your system verifies status
  → Order fulfilled
```

### Transaction vs settlement (two separate stages)
- **Transaction status**: whether the customer's payment succeeded → use to fulfil orders
- **Settlement status**: whether money has actually reached your bank account → use to reconcile
- Settlement happens on a delay depending on payment method

### Money out and float
- Payouts/refunds draw from a **float** (pre-funded balance), NOT from incoming payments
- If float is empty, neither payouts nor refunds process
- Top up float before you need it (clearing takes time)
- Returned payouts come back to the float

---

## 2. Ozow APIs

### Which API to use

| API | Status | Use for |
|-----|--------|---------|
| **One API** | Current | Payins, refunds, settlements, recurring payments |
| **Payouts API** | Current | Payouts |
| **Payments API** | **Deprecated** | Existing integrations only. Supported but not target for new work |

### Base URLs

| API | Production | Staging |
|-----|-----------|---------|
| One API | `https://one.ozow.com` | `https://stagingone.ozow.com` |
| Payouts API | `https://payoutsapi.ozow.com/v1` | `https://stagingpayoutsapi.ozow.com/v1` |
| Payments API | `https://api.ozow.com` | `https://stagingapi.ozow.com` |

### Authentication

| API | Credential | How |
|-----|-----------|-----|
| One API | OAuth 2.0 client credentials | Exchange client ID + secret at token endpoint → Bearer token |
| Payouts API | API key | Send key in `ApiKey` header |
| Payments API | API key → bearer token | Send API key to `/token`, use returned token on `/secure/*` |

### Conventions
- **Paging**: `limit` + `offset`, follow `links.next`
- **Amounts**: objects `{ "currency": "ZAR", "value": 250.00 }`, not bare numbers
- **Correlation IDs**: `X-Correlation-ID` header for tracing
- **Idempotency**: use idempotency keys on supported operations
- **Field names**: copy exactly as written (including known misspellings)

### Environments
- Staging is fully isolated, has own credentials
- Money in: can test in production (test transactions settle to your bank)
- Money out: MUST test in staging first, formal Ozow sign-off required
- **Staging moves real money unless you use Ozow Demo Bank**
- Production credentials available in Ozow Dashboard (never sent to you)
- Staging credentials issued on request (contact account manager or support@ozow.com)

---

## 3. One API — Create payment

### Endpoint
```
POST https://one.ozow.com/v1/payments
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json
```

### Request body
```json
{
  "siteCode": "YOUR_SITE_CODE",
  "amount": { "currency": "ZAR", "value": 100.00 },
  "merchantReference": "ORDER-001",
  "expireAt": "2026-12-31T23:59:59Z",
  "returnUrl": "https://yourstore.com/order-complete"
}
```

### Response
Returns a payment URL. Send customer to this URL to complete payment.

### Webhook
Ozow notifies your webhook on payment completion. The customer landing on your success page is NOT proof of payment — always verify via webhook.

---

## 4. Payment methods (money in)

| Method | Customer pays with | Notes |
|--------|-------------------|-------|
| **Pay by Bank** | Bank account, authorised with bank | Enabled by default, irrevocable once confirmed |
| **Card** | Visa/Mastercard | ~50% of e-commerce spend |
| **Apple Pay** | Card saved to iPhone/iPad/Mac | Fast mobile checkout |
| **Google Pay** | Card saved to Google account | Fast mobile checkout |
| **PayShap Request** | Cellphone/account number, approved in banking app | Real-time, no credentials shared |
| **Buy Now Pay Later** | Instalments across two paycheques | For larger baskets |
| **Voucher** | Cash voucher bought at retailer | For customers without bank/card |
| **Crypto** | Crypto wallet, paid out in rand | For crypto-holding customers |

## Money out

| Method | What it does |
|--------|-------------|
| **Payout to bank** | Send money to SA bank account (system or Dashboard) |
| **Payout to voucher** | Send money to cellphone as voucher (for unbanked recipients) |

### Recurring payments
Charge a customer repeatedly on one authorisation.

### Settlements and refunds
- Transaction status → fulfil orders
- Settlement status → reconcile bank account
- Refunds draw on your float (pre-funded balance)

---

## 5. No-code payment requests (Ozow Dashboard)

### Create single payment request
1. Navigate to **Payment Requests** → **Create** → **Create** (single)
2. Fill in: Site, Customer name, Amount (fixed or variable), Payment reference, Delivery method (SMS/Email/WhatsApp)
3. Click **Create Request** → green banner confirms delivery
4. Retrieve: request details, status (Pending), Payment URL
5. Track: **Payment Requests → View Requests** or **Transactions → View Transactions**

### Bulk payment requests
1. Download Excel template from **Payment Requests → Create → Bulk Payment Request**
2. Complete columns: Site code, Country code (ZA), Currency (ZAR), Amount, Transaction reference, Bank reference, Is test (false), Allow variable amount, Variable amount min/max, Recipient address, Correspondence type (Email/SMS/WhatsApp), Customer, Expiry date UTC, Cancel/Error/Success/Notify URLs
3. Upload template → requests sent immediately
4. View results: **Payment Requests → View File Bulk Payment Requests**

### Statuses
- **Complete**: all sent successfully
- **Completed with errors**: some lines failed (download result file for errors)
- **Error**: technical error, redo upload

### Message templates
- Customise SMS/Email/WhatsApp messages sent with payment links
- Email/SMS templates: approved immediately
- WhatsApp templates: 24-48h review period
- Only one template per delivery method
- If no template created, Ozow default is used

### Request Portal (simplified dashboard)
- For payment collection teams without full portal access
- Supports QR code delivery (leave delivery method + recipient empty)
- No merchant account details visible
- Contact support@ozow.com for access

### QR code creation
1. Log in to Request Portal
2. Create payment request (leave delivery method + recipient empty)
3. QR code displayed on confirmation screen
4. Download and save

---

## 6. Integration with Digivas Connect

### Current state
- Ozow is already a payment rail in the Digivas Connect brand (Load Funds via Ozow Instant EFT)
- The Kazang app uses Ozow for wallet top-ups (product 20066, `requestPaymentURL` → `Confirm`)
- Sales Rep sends Ozow links to customers via WhatsApp
- **Defect (2026-11-19)**: Ozow SMS link lands on operator device, not customer. Workaround: operator forwards link via WhatsApp.
- No Ozow merchant account credentials in the lab yet

### Proposed integration

#### A. Standalone Ozow payments (API)
- Use One API (`POST one.ozow.com/v1/payments`) for customer-facing payments
- OAuth 2.0 client credentials (client ID + secret → Bearer token)
- Webhook handler for payment confirmations
- Auto-credit on payment completion

#### B. No-code payment requests (Dashboard)
- For manual/assisted sales (Sales Rep creates links in Ozow Dashboard)
- Send via SMS, Email, or WhatsApp
- Track status in Dashboard

#### C. Ozow MCP tool (like `kazang_load_funds`)
- `ozow_create_payment` — create payment, return URL
- `ozow_payment_status` — check payment status
- `ozow_refund` — refund a payment (draws on float)
- Safety gates: act mode, amount validation, customer confirmation

### Money flow (Digivas Connect end-to-end)
```
Customer wants R4 OTT voucher
  → Sales Rep creates Ozow payment link (R4)
  → Customer pays via Ozow (Instant EFT)
  → Money → Kazang operator wallet (auto-credit via product 20066)
  → Operator uses wallet balance to vend OTT voucher (kazang buy)
  → Voucher PIN delivered to customer via WhatsApp
```

### Standalone Ozow money flow
```
Customer pays via Ozow payment URL
  → Ozow processes payment
  → Money → Ozow merchant account
  → Ozow settles to merchant bank account (T+1 or T+2)
  → Float funded separately (for refunds/payouts)
```

### Safety gates
- Payment creation requires act mode
- Amount validation (min/max limits)
- Customer confirmation before payment link generation
- No auto-spend — owner go for any payment above threshold
- Refunds/payouts require float (pre-funded balance)

---

## 7. Prerequisites (not yet met)

- [ ] Ozow merchant account (sign up at ozow.com/merchants)
- [ ] Profile linked to merchant (fix "Unauthorized Access" error)
- [ ] Production credentials (client ID + secret) from Ozow Dashboard
- [ ] Staging credentials (on request from account manager)
- [ ] Webhook endpoint for payment notifications
- [ ] Return URL for payment completion redirect
- [ ] Message templates (WhatsApp needs 24-48h approval)

**Admin task delegated**: Contact Ozow support (support@ozow.com) to check if merchant account exists and guide registration/linking.

---

## 8. Related docs

- `KAZANG-PHOENIX-RE.md` — Ozow as product 20066 in Kazang
- `DIGIVAS-CONNECT-PAYMENTS-BRAND.md` — Ozow as payment rail in brand
- `KAZANG-MCP.md` — Kazang MCP server (includes `kazang_load_funds`)
- `CUSTOMER-LANGUAGE-AND-ISSUES.md` — customer payment language patterns
- `KAZANG-PRODUCT-CATALOG.md` — Ozow Instant EFT in merchant/supplier category

## Customer-facing payment methods (RECORDED/OWNER 2026-11-19 22:23Z)
Ozow is one of four methods we offer customers: **Ozow link** (Instant EFT), **Standard Bank Instant Money**, **Nedbank Cash Send** (app tile "Nedbank Cashout"), and **1Voucher**. Ozow is the *link-based* rail; the money-transfer and voucher methods are alternatives. See `VAS-APP-PRODUCT-MAP.md` for the authoritative list and naming variants.
