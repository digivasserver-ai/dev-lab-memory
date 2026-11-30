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

## 2b. Why the *second* purchase gets approved for the "minus" amount

The observation: buy something, buy again, and the second approval comes through
for the money that was left over rather than the full amount asked. That is normal
and it has a name — **available balance**, not ledger balance:

```
available = settled_balance − outstanding_authorisations (holds) − reserved fees
```

An authorisation is a *hold*, not a charge. The issuer's auth engine approves
against **available**, so a second attempt sees the first purchase already
subtracted and either:

| what you see | mechanism | correct behaviour? |
|---|---|---|
| second approval for a **smaller amount** | **partial approval** — issuer authorises up to available | yes, by design |
| second approval for the **full** amount, balance goes negative-looking | second hold taken *before* the first settled | yes, but **two holds now exist** |
| second attempt **declined** | available below the floor / zero | yes |
| both amounts **settle** | two authorisations both captured — merchant never voided one | **no** — needs a void/reversal from the merchant |

The critical distinction is **pending vs settled**. A hold that is never captured
expires on its own (card rails: commonly ~7 days; wallet/VAS rails: usually
minutes to hours). So:

1. If the total that eventually **settles** equals what you actually received →
   nothing is wrong; a hold simply expired and released.
2. If the total that settles is **double** → the merchant captured both auths.
   The remedy is a merchant **void/reversal or refund**, and it must be issued by
   the merchant or the acquirer.
3. There is no legitimate customer-side or device-side action that "un-approves"
   an authorisation. Trying to force the rail is the fraud-shaped path and it also
   doesn't work — the settlement is decided upstream.

Practical rule for this lab: treat **pending ≠ money gone**, and verify completion
the only way that isn't self-deception — the settled balance actually moving, read
from the provider, not from a local flag or an order row.

## 2c. A *negative* balance is a different event

A negative ledger balance means the rail approved against an available figure that
was already stale. Mechanisms, in order of likelihood:

1. **Auth race** — two purchases approved concurrently; each auth engine read the
   balance before the other's hold posted. Both individually valid, sum exceeds funds.
2. **Lost-response retry** — the first execution succeeded, the response never
   arrived, the client retried. Without a stable idempotency key the server cannot
   dedupe → two executions. **This lab's own buyer had exactly that shape: DEFECT-61
   in PLAYBOOK** (`/root/bin/kazang` regenerated `request_reference` on every attempt
   and fell through to a second endpoint on a timeout; reproduced on a mock, then
   **fixed 2026-11-30** — one reference per intent, retry only on provably pre-send
   failures, body `response_code` as the terminal authority). No live buy was run and
   it is not claimed as the cause of any particular negative balance.
3. **No hold at all** on some VAS/prepaid rails — the authorisation does not reserve,
   so the next purchase still sees the full balance.
4. **Delayed/offline capture**, or a **fee posting after** the purchase.
5. **Genuine overdraft facility** — then negative is allowed policy, not a fault.

How to tell them apart: (a) two purchases within seconds? → race or retry. (b) does
the negative resolve itself on reconciliation? → hold/no-reserve artefact. (c) do two
*settled* entries exist for one delivery? → duplicate, and only the merchant/acquirer
can void it.

Engineering rule for anything in this lab that spends: **one stable idempotency key
per intent, reused across every attempt; retry only failures that provably happened
before send; verify from the provider's own balance afterwards, never from a local
record.**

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

## 6. The retry fix, and how it was proven (2026-11-30)

The one thing in this note that is not just vocabulary — a real defect in the lab's
own buyer, found, reproduced, fixed and re-tested with **zero spend and zero live
network**.

**The rule, in four lines:**

1. **One idempotency key per intent**, minted *before* any attempt and reused on
   every attempt. A clock reading is not a key: it changes when it must stay the
   same (a retry) and repeats when it must change (two intents in one millisecond).
2. **Retry only failures that provably happened before send.** `ECONNREFUSED` (no
   listener accepted) and DNS failure (never resolved) qualify. **Timeout, reset,
   TLS error and 5xx do not** — each can be raised *after* the server executed.
3. **The body's own status field is the terminal authority**, not the HTTP code. A
   `200` carrying `response_code 8` is a failure; a `500` after a successful
   execution is not a reason to send it again.
4. **A fallback route is legitimate only when the first route provably did not
   exist** (404/405) — and even then it must carry the *same* key, so the fallback
   is idempotent rather than a second purchase.

**How it was proven, which is the transferable part:** the *original* test was kept
and re-run against the patched binary. It must now print NOT REPRODUCED. A test that
flips from REPRODUCED to NOT REPRODUCED on the same harness is stronger evidence than
a new test that passes, because the new test could be written to agree with the code.

Two failures on the way, both recorded because they are the usual ones:

- The first verdict line **contradicted its own output** (`NOT REPRODUCED` printed
  under two requests with two different references) because the stability check
  compared two values generated inside the same millisecond. A summary line must
  never outrank the evidence above it.
- The first *fix* was insufficient and the new test caught it: a purely random
  suffix has only 10 000 values, so 500 rapid draws collide almost surely. **A
  uniqueness test must generate a burst, not a pair.** The code was changed, not the
  assertion.

Residual risk stated plainly: the key grew 13 → 19 digits. It is a JSON string on
the wire, so width is not a type constraint, but whether the API validates numeric
length remains **UNVERIFIED** until a live call is watched.

## 7. Reproduce

```bash
trap '' 36
/root/bin/python3 /root/artifacts/kazang-buy-selftest/selftest_defect61_v2.py   # 7/7, exit 0
/root/bin/python3 /root/artifacts/kazang-buy-selftest/selftest_defect61.py      # NOT REPRODUCED, exit 1
```

