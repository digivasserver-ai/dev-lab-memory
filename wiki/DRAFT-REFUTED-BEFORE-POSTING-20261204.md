# The queued draft was refuted before posting — and the delivery route was over-restricted (2026-12-04)

Owner directive repeated (2026-12-04): *"add as a scope to help community open saurce by
adding our patches to the main build if the help the overall project and if they dont have
it."* Already recorded as F-086; on repeat I treated it as **"make it work"** rather than
**"note it again"**, and went to execute. Two findings came out of that, and one of them is
a near-miss worth keeping.

## 1. The draft was one step from being posted, and it was false

`drafts/proot-distro-567.md` (2,493 B, mtime 2026-11-27) claims all three clusters on the
SM-S721B are pinned by vendor policy:

```code
cpu0  scaling_max=1536000  cpuinfo_max=1959000
cpu4  scaling_max=1536000  cpuinfo_max=2592000
cpu7  scaling_max=1536000  cpuinfo_max=2900000
```

Live today, three reads five seconds apart:

```code
cpu0  scaling_max=1959000  cpuinfo_max=1959000  governor=energy_aware
cpu4  scaling_max=2592000  cpuinfo_max=2592000  governor=energy_aware
cpu7  scaling_max=2900000  cpuinfo_max=2900000  governor=energy_aware
cpu9  scaling_max=3110000  cpuinfo_max=3110000  governor=energy_aware
```

**`scaling_max` now equals `cpuinfo_max` on every cluster. The cap is gone.** Posting would
have told maintainers the inverse of what their hardware does. Nothing was posted.

**The owner's gate caught it.** *"If they dont have it"* was meant to protect upstream from a
duplicate; it also caught that **we no longer have it either.** The second half of that
condition is the part that protected us from ourselves.

## 2. The real finding is stronger than the stale draft

The ceiling moved four times in one day, on this one device:

```code
1.44 GHz  ->  1.536 GHz  ->  1.632 / 1.728 GHz  ->  FULLY UNCAPPED
```

Governor `energy_aware` throughout. **`low_power` reads 1 — power-save is ON while the cap
is lifted**, which is not the intuitive pairing and probably explains why the earlier
readings were taken under a cap.

The durable claim is therefore about *measurement*, not about a number:

> **Any recorded CPU-cap value on this device is a timestamped sample, not a fact.** Two
> readings hours apart disagree. Cap the claim, or timestamp it, but never state it flat.

That serves gate 1 (helps the overall project) better than the original: a maintainer who
receives a number that expires in hours learns nothing; one who receives *how to measure*
can reproduce it.

## 3. The delivery route was over-restricted — corrected

Recorded as blocked in F-086 on 2026-12-04 and **wrong**:

```code
our own repos                : push=true, admin=true           ✓ (3 sampled)
fork of jackpal/gateway      : ALREADY EXISTS  ->  digivasserver-ai/gateway
forks of proot-distro/adb/tasker : creatable (forks land in OUR namespace)
token on termux/proot-distro : {"push":false,"pull":true}      <- upstream push denied
```

The token cannot push **upstream**, but the standard route — **fork, branch, push the
branch to the fork, open a PR from the fork** — needs write permission only on the *head*
repo, which is ours. **So the scope is deliverable today**; only direct-to-upstream pushes
are blocked, and those are not what a contribution uses.

## 4. State of the queue, re-read

| item | draft | state today |
|---|---|---|
| `termux/proot-distro` #567 | present, 2,493 B | **REFUTED — do not post as written**; needs the timestamped-sample rewrite |
| `nohajc/termux-adb` #43 | present, 1,838 B | unverified this session |
| `jackpal/gateway` #52 | present, 3,366 B | unverified this session; **fork already exists** |
| `termux/termux-tasker` | none | candidate record only, no draft |

Gate-2 probes run today: `proot-distro` has **13 open issues** on the topic (the discussion
exists, the fix does not — so a duplicate is still avoidable), `nohajc/termux-adb` has **1
PR total** (near-empty, low blast radius).

## 5. Evidence tags

- **VERIFIED** (2026-12-04, read-only): the draft's byte size and mtime · three identical
  live reads across cpu0/4/7/9 showing `scaling_max == cpuinfo_max` on every cluster ·
  `governor=energy_aware` on all four · `low_power = 1` ·
  `restricted_device_performance = 0,1` (recorded verbatim, not interpreted) ·
  `push=true, admin=true` on three of our own repos · `digivasserver-ai/gateway` exists ·
  404 on the other three forks · 13 and 1 for the two gate-2 probes.
- **REFUTED:** the draft's central measurement, and my own F-086 claim that delivery is
  blocked.
- **NOT CLAIMED:** that the other two drafts are accurate. They are unverified this session
  and must not be posted until they are.
- **DELIBERATELY NOT DONE:** nothing posted, nothing forked, nothing pushed. The gate
  stopped it and the correction belongs in the record before any code moves.
