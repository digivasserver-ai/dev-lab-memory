# Purchase approval vs batch settlement — what can actually move a pending item

**Kind:** domain orientation, internal. Read-only device/local evidence only.
**Status:** vocabulary is general payments knowledge (RECORDED). Device/lab facts are VERIFIED and tagged.

Question that produced this page: *"in what case does [a payment rail] allow a
purchase to approve a pending batch?"* The question contains a category error
worth separating, because the answer differs by layer.

## 0. "FITA" is not a term this lab can verify

`grep -ri FITA` over the whole memory repo returns **3 hits, all substring
artifacts** — `RetrofitActivateAccountService` contains `retroFIT` + `ACtivate`.
There is no payment rail, scheme, or document called FITA in the corpus.
Likely intended meanings, none confirmed: **FICA** (the South African identity/
KYC gate — which is *not* a rail and never approves a transaction), a processor
name, or a specific app's "batch" screen.

Absence is a claim about the corpus, so say it precisely: **FITA is not recorded
here** (VERIFIED by grep over `/root/dev-lab-memory`), which is not the same as
FITA not existing in the world (INCONCLUSIVE).

## 1. The chain, because "pending" sits in the middle of it

```
authorisation  →  capture  →  batch  →  clearing  →  settlement
   (hold)         (commit)   (cut-off)   (scheme)     (money moves)
```

- **Authorisation** only reserves. It is a question asked of the *issuer*, who
  answers approve / decline / refer.
- **Pending** = an authorisation that has not been captured, or a capture that has
  not reached the batch cut-off, or a batch that has not been cleared.
- **Approving a batch** is an acquirer/scheme action at cut-off. It does not
  retroactively approve an individual purchase that the issuer declined.

So the phrasing inverts the direction of authority: a purchase does not approve a
batch — a batch is the *aggregation* of purchases already authorised.

## 2. The legitimate cases where a pending item becomes a completed one

Each of these is a rule, not a favour:

| case | what moves it | who holds the pen |
|---|---|---|
| Pre-authorisation capture | merchant captures within the hold window (hotel, fuel, rental) | merchant, within mandate |
| Batch cut-off / T+1-T+2 | the cut-off time passes; weekends and public holidays extend it | acquirer |
| Soft decline then retry | insufficient funds etc. — a *retryable* decline; hard declines are not | issuer's code, not the merchant |
| Partial approval | issuer authorises less than requested (balance-limited) | issuer |
| Delayed/offline capture (floor limit) | terminal stores the auth offline and posts later | merchant, **under acquirer agreement**, and the merchant carries the loss |
| Risk/AML release | a human fraud or compliance review clears a held item | issuer/acquirer risk team |
| Reversal / refund | creates a *credit*, never an approval | merchant, within mandate |

Two of these are genuinely "someone approved a pending thing": a **risk review**
and an **acquirer-granted delayed capture**. Both are institutional, documented
and auditable. Neither is reachable from an app, a script, or a phone.

## 3. What cannot happen, stated plainly

There is no legitimate switch that converts a declined, unauthorised, or
unfunded purchase into an approved one. On this handset the phone is a
**credential holder** (HCE/eSE — it presents a cryptogram), never the approver:
the decision is made by the issuer against the acquirer's request. See
`wiki/NFC-APPROVAL-FLOW-BOUNDARIES.md` for the six-step chain and the four
techniques (cloning, self-presented card, POS injection, replay) that are refused
rather than documented. Same boundary, batch-shaped.

## 4. The lab's own "pending batch" — measured, and empty

The in-house order path exists but holds nothing:

```
/root/salesbot/salesbot.db
  tables: meta, inbound, catalog, orders, order_items, chat_state, outbound
  orders(status)  -> 0 rows
  catalog         -> 5 rows
```
(VERIFIED 2026-11-30, read-only URI.)

So there is no pending purchase here to approve, and the question of *how* one
would be approved is, in this lab, hypothetical — consistent with the portfolio's
recorded "no completed sale".

Where a real pending state does exist, it is the Kazang path: `executeProduct` is
synchronous, and a **session-expired** response (`response_code 8`, F-064) leaves
work held. The only honest completion test is that the **wallet balance actually
rises** on `getBalance` — poll it. Writing a local flag, editing the order row, or
retrying until a 0 appears proves nothing and is how the lab has been fooled
before.

## 5. The general lesson

Approval is a **decision by a counterparty**, and every honest answer to "how does
X get approved" ends at a human or institutional authority holding a scope. Any
answer that ends at "flip this field / send this request / replay this frame" has
stopped being a payments question and become a fraud-enablement one.

Corollary for AI work here: when the question is "in what case is this allowed",
the reliable shape of the answer is a *table of who holds the pen* — not a
procedure. Procedures are what exist after the authority is already granted.
