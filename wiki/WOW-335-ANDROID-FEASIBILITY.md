# World of Warcraft 3.3.5a → Android: feasibility

**2026-11-10.** Scoped against the live device (`r12s`, SM-S721B / Exynos 2400e,
Android 16) and the current upstream repos. Prompted by the apkvision pricing
question: whether a 3.3.5a private-server client is a candidate "community port".

Short answer: **not on this phone, and not as a client port.** Three independent
blockers, one of which is architectural and measurable.

---

## 0. "Port" is four different products

| meaning | work | verdict here |
|---|---|---|
| **client port** (what people mean) | Wine + x86→ARM translation, or a reimplementation | blocked (see 1–3) |
| **server port** | AzerothCore / CMaNGOS on arm64 | **already solved upstream, and buildable here** |
| **companion layer** | touch controls / HUD for people already running Winlator | legal, shippable, unbuilt by anyone |
| **streaming** | Moonlight/Sunshine from a PC | exists, nothing to build |

Most of the "can we port WoW" question collapses once you separate these. The
client is the immovable part; the server and the UI are not.

---

## 1. Architecture — VERIFIED, fatal on this device

```
$ /root/adb_main.sh shell 'getprop ro.product.cpu.abilist; getprop ro.product.cpu.abilist32'
arm64-v8a
                        <- empty: no 32-bit ARM ABI exposed to apps
```

`ro.product.cpu.abilist64 = arm64-v8a`, `abilist32` empty. This is an
**arm64-only device**: the kernel/userspace exposes no aarch32 execution, so a
32-bit ARM ELF cannot run at all.

Why that matters: the 3.3.5a `Wow.exe` is a **32-bit PE** (RECORDED — the Windows
64-bit client arrived much later in WoW's life). The normal way anyone runs it on
Android is Winlator (`brunodev85/winlator`, ★19,916 — *"running Windows
applications with Wine and Box86/Box64"*), and Box86 is itself a 32-bit ARM
binary. On this phone it cannot even be loaded.

### The escape hatch, quoted from box64's own README

```
Box64 requires 64-bit libraries on the host system ... For 32-bit binaries, use Box86 or Box32.
**Note**: You can use Wine WOW64 build to run x86 Windows programs in Box64-only
environments, this is still experimental, but it works in most cases.
```

So it is **not literally impossible** — Wine's WoW64 build runs 32-bit Windows
code inside a 64-bit Wine, which Box64 can host. But the upstream author labels
that path **experimental**, and it is the least-tested combination, on the least
supported GPU:

```
ro.hardware.vulkan = samsung      # Xclipse 940 (RDNA2-based), Exynos s5e9945
```

Winlator's performant graphics paths (Turnip, Vortek) are built around Adreno.
Xclipse is the outlier. Expect the WOW64-on-Box64 path to be the *first* thing
that breaks graphics driver assumptions.

---

## 2. Storage — VERIFIED

```
$ df -h /data
/dev/block/dm-72  224G  212G   14G  95% /
```

14 GB free. A full 3.3.5a client data tree (`Data/*.MPQ`) is ~15 GB (ESTIMATE —
typical install size, not measured here), plus a Wine prefix of 1–2 GB. It does
not fit, and the margin is not recoverable by pruning: a locale-stripped copy is
still >10 GB.

Immediate reclaim available, and due anyway: `/sdcard/Download/APKVISION` is
**4.0 GB** (`du -sh`) holding the 1.93 GB FIFA repack from the triage doc.

---

## 3. Legal — RECORDED, and worse than the FIFA case

- This is **not abandonware**. Blizzard still monetises this exact content
  (WoW Classic progression realms) and has enforced continuously against private
  servers: *Blizzard v. Scapegaming* (2010, US$88 M judgment), the Nostalrius
  C&D and shutdown (2016), and ongoing pressure on large private realms.
- Redistributing a 3.3.5a client = the FIFA 16 UT problem in
  `wiki/APKPORT-SITE-TRIAGE.md` §4, at larger size and against a more litigious
  counterparty. The APK itself is also 32-bit and unsigned by anyone we control.
- apkvision has **no precedent listing**: a site search for `warcraft` returns
  only *Warcraft Rumble*, Blizzard's own mobile title. There is no established
  "bring your own files" framing for a WoW entry there.

---

## 4. Performance if the blockers vanished — ESTIMATE, not measured

3.3.5a is a 2008-era engine with a single-threaded main loop and a D3D9
renderer. Through two translation layers (x86→ARM, D3D9→Vulkan) on a
Cortex-X4-class core, the realistic shape is: open world playable at low
settings, cities and raids not. No measurement exists for this device and none
is possible until it boots, so treat this as a shape, not a number.

---

## 5. What is actually portable: the server

Both major 3.3.5a server projects are alive and building today:

| repo | stars | last push |
|---|---|---|
| `azerothcore/azerothcore-wotlk` | 9,168 | 2026-11-10 |
| `cmangos/mangos-wotlk` | 562 | 2026-11-10 |

C++ / CMake, no x86 dependency, and this proot is aarch64 with gcc and cmake. A
realm hosted **on the phone**, reachable over Tailscale, is:
- genuinely novel (the usual story is a rented VPS),
- scoped in days, not years,
- legally clean **if it ships code only** — `DBC/Maps/VMaps/MMaps` are extracted
  from the user's own client and must never be redistributed.

Constraints measured now: 2.3 GB `MemAvailable` (worldserver wants ~1–2 GB),
14 GB disk against a ~4–6 GB build + ~2 GB database. Tight, but the same order as
things this lab already runs.

## 6. What is actually buildable by us: the touch layer

The emulation problem is solved for Adreno phones. The unsolved problem is that
3.3.5a assumes 104 keys: action bar × pages, target/focus, four movement axes,
camera, chat. No one has shipped a good MMO touch scheme. That is our kind of
work, ships nobody's IP, and is the one piece apkvision could list with our own
signing key.

---

## 7. Recommendation

1. **Do not attempt a client port on `r12s`.** It fails architecture (unless you
   accept an explicitly experimental WOW64 path), fails storage, and fails the
   same legal test the FIFA repack failed.
2. If the goal is "a community thing around 3.3.5a", build the **server** here and
   prove it with a measurement, then decide.
3. If the goal is apkvision revenue, this title is the wrong vehicle: pricing
   unknown, enforcement certain, and their pipeline re-signs the binary with a
   catalogue-wide key (`wiki/APKPORT-SITE-TRIAGE.md` §2).

## 8. Reproduction

```bash
/root/adb_main.sh shell 'getprop ro.product.cpu.abilist; getprop ro.product.cpu.abilist32'
/root/adb_main.sh shell 'df -h /data; head -3 /proc/meminfo'
curl -sS https://raw.githubusercontent.com/ptitSeb/box64/main/README.md | sed -n '54p;96,98p'
curl -sS 'https://api.github.com/search/repositories?q=azerothcore&sort=stars&per_page=3'
```

Tags: device facts **VERIFIED** by the command shown; client bitness and server
sizes **RECORDED/ESTIMATE** as marked; box64 quotes **VERIFIED** from the README.
No claim here is based on an empty probe — the empty `abilist32` is itself the
measured value, not a failed read (exit 0, two agreed fields).
