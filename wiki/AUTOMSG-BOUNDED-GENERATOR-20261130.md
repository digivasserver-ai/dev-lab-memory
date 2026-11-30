# automsg — bounded auto message generator (built + verified 2026-11-30)

A deterministic text composer for the lab's **customer lane**. Built after an explicit
refusal of a payment-fraud request (see `NFC-APPROVAL-FLOW-BOUNDARIES.md`), so its scope
was written to make the refused use impossible rather than merely discouraged.

## What it is / is not

| it IS | it is NOT |
|---|---|
| 8 allow-listed templates: greeting, product families, order acknowledgement, status, follow-up, closing, owner escalation, standing anti-fraud note | a sender — no transport, no API, no file write outside its own audit |
| variable substitution (`--var k=v`) | a price source — no catalog, no amounts invented |
| guardrails **in code**, scanned twice (template source at load, rendered text before return) | a persuasion/approval/payment tool — no such template exists |
| fingerprint-only audit (`template` + variable *names*, never values) | a customer-data store |

## Guardrails (each one verified to fire)

| guard | proof |
|---|---|
| unknown template id | `--render no_such` → rc=2, `unknown template id` |
| missing required variable | `--render order_ack --var name=Thabo` → rc=2, `missing vars: product, ref` |
| PII-shaped value in any variable | `--render greet --var name=+27821234567` → **rc=1, `REFUSED: PII-shaped value`** |
| template that bakes in a price | load-time scan: any `R123`/`ZAR123` in a body fails `--list` with rc=3 |
| template that asks for a secret | load-time + render scan for PIN/OTP/CVV/card-number questions |
| internal or partner names, lab paths, links | forbidden-substring list incl. partner names, `/root/`, `http(s)://`, session-id shapes |

Rule 13 is enforced by construction: templates use generic product families
(airtime, data, electricity, bill payments, vouchers, bus tickets, cash-out, money
transfer) and the standing template actively tells customers **we will never ask for a
PIN, OTP or card details** — the same fraud the refused request was about, countered
from the customer side.

## Two bugs the fail-closed selftest caught (worth recording, both fixed)

1. `cmd_render` read `a.template` while argparse dests `--render` to `a.render` —
   every render crashed with `AttributeError`, which the selftest reported as
   `rc=1` and I first misread as a *refusal*. The rendered text was clean on every
   rule; the crash was the cause. Lesson: a non-zero rc is a symptom, not a diagnosis —
   read the message before naming the rule.
2. the selftest itself passed only `name`/`ref` to templates that also require
   `product`/`stage`, so it reported false `missing vars` failures.

Fixed both; **selftest now reports `0 failures`, rc=0**.

## Files

- `/root/automsg/automsg.py` (composer + guards + selftest, stdlib only)
- `/root/automsg/templates.json` (the allow-list; adding an entry is a code change and is scanned)
- `/root/automsg/audit.jsonl` (fingerprint-only)
- `/root/bin/automsg` (signal-36-protected wrapper)

Usage: `automsg --list` · `automsg --render order_ack --var name=Thabo --var product="R50 airtime" --var ref=A12` · `automsg --selftest`.
Deliberately **not** supervised by `loop_watchdog.sh` (client-invoked, like the other
stdio tools) and deliberately not wired to any send path.
