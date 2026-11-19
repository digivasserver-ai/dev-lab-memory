# Ozow Payment Integration — guide & reference

**Built**: 2026-11-19 | **Source**: Ozow Hub (https://hub.ozow.com/) + lab Kazang CLI experience
**Purpose**: Reference for integrating Ozow payments into Digivas Connect — both the existing Kazang load-funds flow (product 20066) and standalone Ozow payment requests.

---

## 1. How Ozow works in the lab

### Existing flow: Kazang Load Funds (product 20066)
The Kazang app uses Ozow Instant EFT as a wallet top-up method:
1. `POST requestPaymentURL` → `{product_id: 20066, msisdn, amount (cents)}` → returns `confirmation_number`
2. `POST requestPaymentURLConfirm` → `{product_id: 20066, confirmation_number, previous_confirmation_number}` → triggers Ozow to SMS a payment link to the customer's number → auto-tops-up wallet on payment

**Defect (2026-11-19)**: Step 2 returns response_code 0 but the SMS link lands on the **operator device**, not the customer. Workaround: operator forwards link to customer via WhatsApp. No status/resend API exists.

### Standalone Ozow payments (new integration)
For Digivas Connect, we can use Ozow's direct payment API for customer-facing payments:
- `POST https://one.ozow.com/v1/payments` → returns a payment URL
- Customer pays via the URL (redirect or embedded checkout)
- Ozow notifies via webhook on completion

---

## 2. Ozow API reference

### Authentication
- Exchange client ID + secret for an access token (Bearer)
- Token used in `Authorization: Bearer YOUR_ACCESS_TOKEN` header

### Create payment
```
POST https://one.ozow.com/v1/payments
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "siteCode": "YOUR_SITE_CODE",
  "amount": { "currency": "ZAR", "value": 100.00 },
  "merchantReference": "ORDER-001",
  "expireAt": "2026-12-31T23:59:59Z",
  "returnUrl": "https://yourstore.com/order-complete"
}
```

### Response
Returns a payment URL that you send to the customer (redirect, SMS, WhatsApp, etc.)

### Payment methods supported
- Instant EFT (all major SA banks)
- Card payments
- QR code payments
- And more (see Ozow hub for full list)

---

## 3. Integration options

### Option A: No-code (Payment Requests)
- Create payment links in the Ozow Dashboard
- Send via email, SMS, or WhatsApp
- No code needed — suitable for manual/assisted sales

### Option B: API integration (recommended for Digivas Connect)
- Programmatic payment creation via REST API
- Webhook notifications for payment status
- Full automation — suitable for WhatsApp bot / sales pipeline

### Option C: Plugins
- Shopify, WooCommerce, Magento, etc.
- Not relevant for our WhatsApp-first model

---

## 4. Integration with Digivas Connect

### Current state
- Ozow is already a payment rail in the Digivas Connect brand (Load Funds via Ozow Instant EFT)
- The Kazang app uses Ozow for wallet top-ups (product 20066)
- Sales Rep sends Ozow links to customers via WhatsApp

### Proposed integration
1. **Standalone Ozow payments** for customer-facing transactions (not just Kazang wallet top-ups)
2. **Webhook handler** to receive payment confirmations and auto-credit
3. **WhatsApp delivery** of payment links (fixing the SMS delivery defect)
4. **MCP tool** for Ozow payment creation (like `kazang_load_funds` but standalone)

### Safety gates
- Payment creation requires act mode (like Kazang buy)
- Amount validation (min/max limits)
- Customer confirmation before payment link generation
- No auto-spend — owner go for any payment above threshold

---

## 5. Prerequisites

- Ozow merchant account (siteCode + client ID/secret)
- Access token exchange (client ID + secret → Bearer token)
- Webhook endpoint for payment notifications
- Return URL for payment completion redirect

---

## 6. Related docs

- `KAZANG-PHOENIX-RE.md` — Ozow as product 20066 in Kazang
- `DIGIVAS-CONNECT-PAYMENTS-BRAND.md` — Ozow as payment rail in brand
- `KAZANG-MCP.md` — Kazang MCP server (includes `kazang_load_funds`)
- `CUSTOMER-LANGUAGE-AND-ISSUES.md` — customer payment language patterns
EOF
echo "written"