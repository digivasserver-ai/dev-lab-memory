# DEVLAB-DEFINITION

**Adopted 2026-12-08 (owner).** One definition of the lab, the stack it names, and the
boundaries that keep it a claim rather than a slogan. Tags: `VERIFIED` (re-runnable command),
`RECORDED` (owner-stated or doc-stated, not re-measured here), `DEFECT`, `INCONCLUSIVE`.

---

## 1. The definition

> **The lab is a self-hosted cognitive runtime on hardware it owns: a full openSUSE
> Tumbleweed userspace on Android, integrated AI hosted locally and ticking continuously
> over its corpus, kernel-map compute that reads the device only from the layer that can
> see it, and Exynos silicon that is measured rather than assumed.**

Short form (profile / one-liner):

> **Full Tumbleweed on Android · integrated AI · kernel-map compute · Exynos silicon measured.**

Owner's words for the same thing (2026-12-08): *"Full Blown Tumbleweed on android - with
integrated ai and kernel mapping compute and device Exynos overclocking"*, and *"local
hosting ai continuous corpus ticking"*.

**One word is recorded as an aspiration, not a capability: "overclocking".** The CPU clock
ceiling is vendor-controlled and it *moves* (measured capped at 1.44 GHz, then 1.536, then
1.632/1.728, then uncapped, then oscillating minute-to-minute). The lab does **not**
overclock and cannot from its layer:

- `scaling_max_freq` is `-rw-rw-r-- system system`; the shell layer is uid 2000, so no write (VERIFIED 2026-12-08, `adb shell ls -l`).
- Bootloader locked (`flash.locked=1`), verified boot green, no root (`su` absent).

What exists is **clock-cap tracking**: a time series of what the vendor governor is doing,
plus the thermal bill that comes with it. The word "overclocking" may appear in planning
notes; it must not appear in a public capability claim.

---

## 2. The stack

| layer | what it is | boundary / rule |
|---|---|---|
| **L0 Silicon** | Exynos 2400e (`s5e9945`, platform `erd9945`) on SM-S721B / `r12s`; 10 cores A520/A720/X4; 7.06 GiB RAM; zram 12 GiB `lzo-rle` | measured, never assumed; every clock/cap figure is a timestamped sample |
| **L1 Android** | Android 17 / SDK 37; adb shell uid 2000; SELinux Enforcing; locked bootloader; dm-verity enforcing | no root, ever assumed absent until verified |
| **L2 proot** | full openSUSE Tumbleweed userspace (995 rpm packages as of 2026-12-08, zypper, glibc 2.44, gcc 16.2.1) | **a simulated syscall return is never evidence** |
| **L3 Compute** | complete Linux toolchain: compilers, node, java, python, ffmpeg, tesseract, magick, jadx, apktool, aapt2 | read locally before re-deriving (0.37 ms vs 155 ms) |
| **L4 Archive** | append-only facts: source, method, scope, hash, tag, falsifier, correction chain | history is never rewritten; corrections apply at read time |
| **L5 Cognition** | locally hosted AI that ticks continuously over the corpus: memory cycle, revisit scheduler, pulse + confidence gate, local rotor, grounded retrieval | confidence gates action, never truth |
| **L6 Relay** | in-house relay + WhatsApp lane, outbound only through the gate | a fact leaves custody only with its boundary attached |

---

## 3. "Full blown Tumbleweed on Android"

The proot is a complete Tumbleweed userspace, not a minimal chroot: zypper, rpm, gcc, node,
java, python, git, ffmpeg, tesseract, ImageMagick, jadx, apktool, aapt2 all run inside it.
It is the same distribution a desktop or VPS would run, on an aarch64 phone.

Two things must never be confused:

- **The proot's kernel is fake.** `uname -a` and `/proc/version` both report
  `6.17.0-PRoot-Distro` while the device's real kernel is `6.1.162-android14-11`. The proot's
  entire job is to fake syscall arguments and return values; `id -u` says 0 while
  `/proc/self/status` says `10386` (`u0_a10386`, the Termux app uid).
- **`/proc` inside the proot is partly static.** Verified frozen: `uptime`, `loadavg`,
  `stat`, `version`, `vmstat`, `cpuinfo`. `/proc/mounts` reports *Android's* namespace.

So a kernel fact is read over adb, or not claimed. Detail: `wiki/PROOT-FAKES-EVERYTHING-20261204.md`,
`wiki/LINUX-SIDE-VERIFY-20261202.md`.

---

## 4. "Integrated AI" = locally hosted, continuously ticking

The AI is not a chatbot on the side; it is a set of loops over the corpus, each with a
record. The **corpus tick** is the common shape:

```
read a slice of corpus -> score/observe -> append a record (provenance + hash)
      -> next beat checks the last prediction -> confidence updates
```

| loop | cadence | what it appends |
|---|---|---|
| AI memory layer v2 | 5 min | observations with confidence, reasoning chains, goals, corrections |
| AI memory V3 revisit scheduler | per cycle | hash-chained cycles + Merkle digests (coverage provable) |
| Sentinel T-10 | node 10 s / hub 60 s | heartbeat chain; gaps enumerated and signed |
| lab-time pulse | per beat | intervals `attended` / `blind` / `unobserved`; prediction checks |
| relay pipeline | per fact | INGEST -> SCORE -> GATE -> RENDER -> RELAY -> AUDIT |

Locally hosted: the rotor model is a 0.8B quantised GGUF served by local Ollama. Its job is
narrow classification/routing, one line, `think:false`; the deterministic pulse code makes
the decisions. Grounded retrieval comes from the LEBA corpus (SQLite FTS5) and the library
base.

**The tick is what makes it a runtime rather than a folder of documents.** The corpus is
never rewritten by the tick; it is only appended to, with provenance.

---

## 5. "Kernel-map compute"

Compute whose output is a map of the device: what the kernel is, what it allows, what the
process tree holds, how memory is split, which clocks exist. It is valid only on the layer
that can see the answer.

VERIFIED examples (2026-12-02):
- `CONFIG_ARM64_VA_BITS_39=y`, 4 KB pages, 3 translation levels, `ARM64_SW_TTBR0_PAN=y`; userspace 512 GiB TTBR0 / kernel 512 GiB TTBR1 (from `/proc/config.gz`).
- `CONFIG_PROC_KCORE` **not set** (compiled out), `/proc/kallsyms` EACCES, `/dev/mem` ENOENT.
- MIDR: `0xd80` x4 = Cortex-A520, `0xd81` x5 = Cortex-A720, `0xd82` x1 = Cortex-X4 (ARMv9.2 features `sve2 bf16 i8mm`), corroborated by `/proc/device-tree/cpus/cpu-map`.
- Device process census: 976 processes at the Android layer vs ~115 visible in the proot (hidepid=invisible) - the proot figure is correct *for its layer*, never for the device.

Rule: **inside the proot a simulated value is never evidence; only a bind-mounted real file
is.** `/proc/self/status` over `id`; a fill test over `findmnt`; `dd` over `stat -f`;
anything about the device over adb.

---

## 6. "Exynos device" - measured, not overclocked

Identity (VERIFIED): SM-S721B / `r12s`, Exynos 2400e (`ro.soc.model=s5e9945`,
`ro.board.platform=erd9945`), 10 cores in 3 clusters, hardware maxima 1.959 / 2.592 /
2.900 / 3.110 GHz, 7,397,724 kB RAM, zram 12 GiB `lzo-rle` (measured 4.27x compression).

**The ceiling moves.** Samples across one week: 1.44 GHz on every cluster -> 1.536 ->
1.632/1.728 -> fully uncapped -> oscillating between consecutive 60 s samples. 2026-12-08
probe: cpu0 `scaling_max=1959000 = cpuinfo_max`. A recorded cap is a **timestamped sample,
never a constant**; the time series is `/root/metrics/device.csv` (collector
`/root/bin/device_metrics.py`).

Thermal is the bill for the speed: Android reported Thermal Status 3 = SEVERE at one point
with the clocks uncapped. Both facts are true at once and neither cancels the other.

---

## 7. Self-hosted cognition - where this sits

Category (owner research, `RECORDED` from a pasted summary, not verified in this session):
self-hosted cognitive runtimes / memory layers for coding agents - persistent memory,
background cognition loops, multi-agent state, on your own hardware (examples named:
PAR, Nora, Stash).

**What we already have that fits** (VERIFIED in the lab): persistent state across sessions,
a background cognition loop under supervision, a hash-chained revisit scheduler, continuity
evidence with gaps, a confidence gate, grounded retrieval, a local model, MCP surfaces, and
hardware ownership.

**What is missing to be *of* that category**: nothing installable by a stranger (no package,
no image, no README they can follow), no knowledge graph, no multi-provider model support,
no public name/repo, portability untested.

**The wedge, if it is built**: one stdlib MCP memory server over SQLite exposing
`archive_fact`, `search_facts`, `score_confidence`, `decide_relay`, `coverage_status` -
the archive + gate + relay in five verbs, where every decision returns its inputs and
`unobserved` is a first-class answer. Do not claim the category until a stranger can run it.

---

## 8. What the lab is not (do not claim)

- No root. No overclocking. No custom kernel.
- No trained lab model - the rotor is a stock 0.8B classifier; the home-model project is a
  plan whose training step is external and never ran.
- No shipped product in the self-hosted cognition category.
- No completed sale (wallet R0.00).
- Nothing unsupervised is "production-grade".
- No customer data, credentials, provider endpoints or session ids in any public text.

---

## 9. Verify it

```bash
# identity and build
/root/adb_main.sh shell getprop ro.product.device ro.soc.model ro.build.version.sdk
# clock cap is writable? (expected: system:system, we are 2000 -> no)
/root/adb_main.sh shell 'id -u; ls -l /sys/devices/system/cpu/cpu0/cpufreq/scaling_max_freq'
# the proot's kernel is fake
uname -r; /root/adb_main.sh shell uname -r
# the proot fakes identity
id -u; grep '^Uid:' /proc/self/status
```
