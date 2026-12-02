# Recreation test of documented events (2026-12-02)

**Question:** do the events written down in the lab's docs actually reproduce
when recreated from scratch, or were they recorded once and trusted since?

**Method:** re-run the generators and re-probe the device, then verify with an
**independent** checker rather than the artifact's own self-check. All device
work read-only. Nothing changed on the phone.

---

## Recreation 1 — skimatic sandbox event stream

`/root/skimatic_sandbox/simulate_events.py` regenerated (5 fictional events,
virtual hold, no device access).

### Reproduced

| property | expected | recreated | verdict |
|---|---|---|---|
| event count | 5 | **5** | ✅ |
| allow decisions (uid 2000) | 2 | **2** | ✅ |
| deny decisions (uid 10490) | 3 | **3** | ✅ |
| hold value passed | 0.4 s | **0.4 s** | ✅ |
| test suite | 9/9 | **9/9 PASS** | ✅ |
| digests unique | yes | **5/5 unique** | ✅ |
| chain integrity | intact | **PASS** (re-derived) | ✅ |

Structure and policy behaviour reproduce exactly.

### DEFECT — the printed log cannot be independently verified

The audit digest is computed over `opened_at:.6f` (microseconds), but the event
stream **prints** `opened_at:.3f` (milliseconds). Measured on two events
74 µs apart:

```
raw floats : 1796211735.2837012 , 1796211735.2837758
printed 3dp: 1796211735.284     , 1796211735.284      <- IDENTICAL
digest 6dp : 1796211735.283701  , 1796211735.283776

re-derive with 3 dp -> FAIL
re-derive with 6 dp -> PASS
```

Two consequences:

1. **The published stream is lossy.** A third party holding only the log cannot
   recompute the chain — they get FAIL on every entry, exactly as this audit did
   on its first pass. The project's own check passes because it still holds the
   live floats in memory, i.e. **the self-check shares state with the thing it
   checks and is therefore not independent evidence.**
2. **Sub-millisecond events are indistinguishable** in the record. Two distinct
   opens collapse to one printed timestamp, so a reader cannot tell whether one
   object was opened twice or two objects were opened.

**Fix (not applied):** print `opened_at:.6f`, or better, print the exact
`repr()` float, or include the digest's own preimage in the output. Any of the
three makes the log self-verifying.

### Note — digests are not reproducible across runs, and should not be

`opened_at = time.time()` is inside the preimage, so every run yields different
digests. **"Same digests" is never the correct reproduction test here**; the
correct test is structural (count, decisions, uniqueness, chain validity). Worth
stating because a naive recreation check would report false failure forever.

---

## Recreation 2 — device probes

Every probe recorded in `wiki/PROC-KCORE-PROOT-ANDROID-PROBE.md` re-run live:

| path | proot | device uid 2000 | matches doc |
|---|---|---|---|
| `/proc/kcore` | DENIED | DENIED | ✅ |
| `/dev/mem` | DENIED | DENIED | ✅ |
| `/dev/kmem` | DENIED | DENIED | ✅ |
| `/proc/kallsyms` | DENIED | DENIED | ✅ |
| `/proc/kmsg` | DENIED | — | ✅ |
| `/proc/self/auxv` | READABLE | READABLE | ✅ |

```
CONFIG_PROC_KCORE is not set   → present (count=1)
proc mount                     → hidepid=invisible,gid=3009
identity anchor                → ro.product.device = r12s, release = 17
```

**All six probes reproduce identically on both layers.** The documented device
state is not stale.

---

## Verdict

| claim | recreation result |
|---|---|
| sandbox proves delay-only does not block | **REPRODUCED** |
| sandbox proves delay+veto blocks | **REPRODUCED** |
| sandbox test suite 9/9 | **REPRODUCED** |
| sandbox audit chain is intact | **REPRODUCED, but only with live state** |
| sandbox log is independently verifiable | **REFUTED — new DEFECT** |
| kcore absent on both layers | **REPRODUCED** |
| kallsyms denied on both layers | **REPRODUCED** |
| hidepid=invisible | **REPRODUCED** |
| device is r12s / Android 17 | **REPRODUCED** |

One new defect found, everything else holds. The defect is the interesting part:
an audit log that only its author can verify is an audit log that proves nothing
to anyone else — which is precisely the standard this lab applies to vendor
claims, applied here to its own artifact.

---

## Evidence tags

- **VERIFIED** (2026-12-02, commands in this session): 5 events / 2 allow /
  3 deny; 9/9 tests; chain PASS at 6 dp, FAIL at 3 dp; raw float spacing 74 µs;
  6 device probes on both layers; `r12s` / `17`; `hidepid=invisible`.
- **RECORDED:** the doc's original claims, which the recreation confirms except
  for independent verifiability (never claimed, so not a contradiction —
  a gap).
- **NOT CHECKED:** whether `test_skimatic.py`'s "audit digests unique/chained"
  assertion would catch the 3 dp collision (it operates on live objects, so
  almost certainly not); the same defect class in the Sentinel T-10 and V3
  chains, which use the same canonical-JSON-plus-hash pattern and are worth the
  same probe.
- **INCONCLUSIVE:** nothing — this recreation closed cleanly.

## Follow-up — the same test applied to the two serious chains

Probed whether `sentinel_t10` and `ai_memory_v3` share the defect. **Neither
does. The sandbox is the outlier.**

| artifact | wall clock in the hash preimage? | verdict |
|---|---|---|
| `skimatic_sandbox` | **YES** — `opened_at` inside the preimage, and printed at 3 dp while hashed at 6 dp | **DEFECT** |
| `sentinel_t10` | **NO, enforced** — `heartbeat.py:226` raises `ValueError("wall clock must stay outside the hash preimage")`; `:356` re-checks every event at verify time | **CORRECT** |
| `ai_memory_v3` | **NO** — `h = sha(TAG_CYCLE + prev + canon(payload))` where `payload` holds only `phase/buckets/touched/strategy`; `now` is written to the separate `ts` column, outside the hash | **CORRECT** |

So the lab had already solved this problem twice, in the two chains that matter,
and the 2026-11-29 sandbox did not carry the lesson across. That is the useful
part of the finding: not that the sandbox is broken, but that the rule existed
in the codebase and was not reused when a new hash-chained artifact was written.

**Rule to carry forward:** never put a wall-clock value inside a hash preimage,
and never print a field at lower precision than the precision it was hashed at.
`sentinel_t10` already enforces the first; nothing enforces the second anywhere.
