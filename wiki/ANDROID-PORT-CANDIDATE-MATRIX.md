# Android port candidates — what actually runs on `r12s`

**2026-11-10.** Built from two questions in a row (WoW 3.3.5a, then Total
Overdose) because they produced *opposite* answers for a reason worth writing
down. The rule below is derived from a measured device property, not from taste.

---

## The rule

> **It is the bitness of the thing that executes, not the age of the game.**

Measured on this phone:

```
ro.product.cpu.abilist   = arm64-v8a
ro.product.cpu.abilist32 = (empty)        # no aarch32 execution at all
```

Consequences:

| what you want to run | needs | works here? |
|---|---|---|
| **32-bit Windows game** (any era) | Box86 → a 32-bit ARM binary | **NO** — cannot even load |
| 32-bit Windows, via Wine WOW64 + Box64 | experimental path, box64 README says so | maybe, unsupported |
| **64-bit Windows game** (x86_64) | Box64 | yes, performance-bound |
| **Console disc** (PS1/PS2/PSP/GC/DS/Switch) | arm64 emulator app | **yes** |
| Native Android / Unity / Unreal | nothing | yes |

The counter-intuitive part: **a 2005 game is harder than a 2015 one.** Total
Overdose (2005) and WoW 3.3.5a (2010) are both 32-bit WIN32 and both die on the
same wall; a 2018 x86_64 title would not.

---

## Candidate matrix

| title | source | route | blocker | verdict |
|---|---|---|---|---|
| **WoW 3.3.5a** | WIN32 PC | Winlator/Box86, or Box64+WOW64 | 32-bit (fatal) + ~15 GB data + enforcement | **blocked** (`wiki/WOW-335-ANDROID-FEASIBILITY.md`) |
| **Total Overdose** | **PS2** | arm64 PS2 emulator | none technical | **open** |
| Total Overdose | WIN32 PC | Winlator/Box86 | 32-bit (fatal) | blocked |
| any PS1/PSP/GC/DS title | console | PPSSPP/DuckStation/Dolphin/melonDS (all arm64) | none | open |
| any x86_64 PC title | PC | Box64 (+ DXVK) | none technical, performance-bound | open |
| any 32-bit PC title | PC | — | fatal | blocked |

## Total Overdose, specifically

RECORDED (Wikipedia REST API): *"Total Overdose: A Gunslinger's Tale in Mexico
… developed by Deadline Games and published by SCi Games for Microsoft Windows,
PlayStation 2 and Xbox"* — 2005.

- **PS2 route is live.** PS2 emulation on Android is healthy and actively
  developed: `Trixarian/NetherSX2-patch` ★2,764 (AetherSX2 4248 base),
  `izzy2lost/PSX2` ★246, `sashkinbro/EmuCoreX` ★245 (pushed today),
  `pontos2024/PCSX2_ARM64` ★156. All are arm64 Android apps, so `abilist32`
  being empty is irrelevant.
- **Storage fits.** Disc image is DVD5 class, ~2–3 GB (ESTIMATE — not measured;
  no image is on this device). 17 GB free on `/data`.
- **Already emulation-capable.** VERIFIED on the phone: `org.ppsspp.ppsspp`
  (PSP) and `com.retroarch` are installed; **no PS2 emulator yet**.

### The catch nobody mentions until the last step

A PS2 "ready to play" package needs two artefacts we cannot ship:

1. **the BIOS** — Sony's code. AetherSX2/NetherSX2 will not boot a game without a
   dumped `scph*.bin` (RECORDED — PCSX2 lineage requirement).
2. **the disc image** — Deadline Games / SCi-Eidos IP, still in copyright.

So the only clean framing is apkvision's own **"Launcher only"** category, which
their FAQ already defines: the user brings the disc and BIOS, we ship the profile.
That also happens to be what a large share of their 241 entries actually are —
their About page concedes *"A native Android build, a recreated engine, an
emulator and a compatibility layer are different ways to play."*

### Catalogue status

VERIFIED — `https://apkvision.org/?s=total+overdose` renders
**"No matches for 'total overdose'"**. Not listed today, so there is no precedent
entry to match and no existing page to inherit traffic from.

---

## What is actually worth building here

Not the emulator (it exists, it is good, and forking it buys nothing). The part
that decides whether an emulator listing is good or bad is the **profile**:

- per-game core settings (EE cycle rate/VU clamping, deinterlace mode, frame
  limit) tuned until it holds frame rate on *this* GPU,
- the **widescreen + no-interlace patch** (NetherSX2 ships a patch DB — Total
  Overdose is fourth-generation-era 3D and benefits heavily),
- a touch layout that a 2005 twin-stick shooter can actually be played with,
- controller mapping for a physical pad.

That is a small, legal, verifiable artefact, and it is exactly the gap their
catalogue has. It also does not require their key to sign anything of ours.

## Reproduction

```bash
/root/adb_main.sh shell 'getprop ro.product.cpu.abilist; pm list packages | grep -iE "ppsspp|retroarch|aether|nethersx2"'
df -h /data
curl -sS 'https://api.github.com/search/repositories?q=ps2+emulator+android&sort=stars&per_page=5'
```

Tags: device facts **VERIFIED** (command shown); emulator/`apkvision` facts
**VERIFIED via API/HTML**; disc size and performance are **ESTIMATE** and labelled.
