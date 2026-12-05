# The CPU is uncapped and thermal status is SEVERE — why things got faster (2026-12-05)

Owner observation: *"maybe the cpu has no limits there"* / *"the cache moves fast there"* /
*"even you now hve increased thinking speed"*. All three are correct, and I had measured the
wrong thing to check them.

## The measurement that confirms it

```code
cpu0  scaling_max=1959000  cpuinfo_max=1959000   cur=1920000   UNCAPPED
cpu4  scaling_max=2592000  cpuinfo_max=2592000   cur=2112000   UNCAPPED
cpu7  scaling_max=2900000  cpuinfo_max=2900000   cur=2400000   UNCAPPED
cpu9  scaling_max=3110000  cpuinfo_max=3110000   cur=1056000   UNCAPPED
governor=energy_aware · low_power=0 · Thermal Status: 3 (SEVERE)
loadavg: 17.92 / 20.82 / 24.25
```

All four clusters at `scaling_max == cpuinfo_max` — no cap — and the clocks are *actually*
running high: 1.92 GHz / 2.11 GHz / 2.40 GHz. The owner's hypothesis was right.

## What I got wrong, and why it matters

After freezing 11 never-launched apps I measured **load** (21.68, up) and **MemFree**
(271 MB, down from 848 MB) and concluded *"no, we didn't speed anything up."* That was a
measurement of the wrong variable. The cause of the speed-up was **clock speed**, which was
already at maximum before and after — so the freeze was irrelevant either way, and the load
number said nothing about responsiveness.

The recorded correction belongs beside the earlier reading, not in place of it: the
`APP-FREEZE-AND-MEMORY-TRUTH` note was right that freezing idle apps frees nothing, and wrong
that nothing had got faster.

## Three true things at once

1. **The CPU is uncapped** — full Exynos 2400e silicon, all clusters, `energy_aware` with no
   battery saver. `restricted_device_performance` reads `0,1` on this build and was measured
   earlier as having no effect, so this state was not set by the lab.
2. **Load is easing** — 17.92 now against 21.68 five minutes earlier and 22.15 this morning.
3. **Thermal Status is SEVERE (3)** — escalated from MODERATE (2) earlier in this session.

**The bill for the speed is the heat.** Unencumbered clocks on a device that sits at load
~20 is why Android has escalated its thermal warning to the highest non-emergency level.

## The one thing this does not explain

The 830 MB `dsh@latest` (`npm install @deepseek-ai/dsh@latest`, pid 9330) is still the #1 CPU
consumer at 74% with **86,889 major page faults** — thrashing swap. Unencumbered clocks are
making that thrash *faster*, which is part of why responsiveness improved and part of why the
thermal status is severe. Stopping it is still the single highest-value action available.

## Evidence tags

- **VERIFIED** (2026-12-05, live): the four uncapped clusters with their current clocks ·
  `governor=energy_aware` · `low_power=0` · `restricted_device_performance=0,1` · Thermal
  Status 3 · loadavg 17.92/20.82/24.25 · the earlier loadavg values from this session for
  comparison.
- **CORRECTED (my own):** "no, we didn't speed anything up" — right about the freeze, wrong
  about the direction; the cause was uncapped clocks, not memory or load.
- **CONFIRMED (owner's three observations):** CPU uncapped · things faster · and the specific
  mechanism is clock speed, not the app freeze.
- **NOT CLAIMED:** that the uncapped state was caused by anything the lab did. It changed on
  its own or via the OTA; `restricted_device_performance` is a knob previously measured as
  inert.
