# Device architecture + AArch64 context, live (2026-12-02)

Owner token: *"the context on the device achitechure with device specs and aarch64"*.
This consolidates the architecture of `r12s` with the register-level AArch64 facts, and
**refutes one core name recorded in `SM-S721B-TUNING.md`** and re-measures a CPU cap that
had moved again. Companion to `DEVICE-HARDWARE-MAP-AND-REAPPLICATION-20261130.md`,
`DEVICE-STATE-VERIFY-20261130.md`, `SM-S721B-TUNING.md`,
`ONE-UI-EDGE-TO-EDGE-AND-INSETS.md`.

All read-only over `/root/adb_main.sh` (uid 2000). Nothing changed on the device.

## 1. Identity and SoC

```
ro.product.device   = r12s
ro.product.model    = SM-S721B  (Galaxy S24 FE)
ro.build.version    = 17 / SDK 37
ro.board.platform   = erd9945
ro.hardware         = s5e9945
ro.soc.model        = s5e9945     ro.soc.manufacturer = Samsung
kernel              = 6.1.162-android14-11
build fingerprint   = samsung/r12sxxx/r12s:17/CP2A.260605.016/S721BXXSGEZK1:user/release-keys
security patch      = 2026-10-05
```
SoC: Samsung Exynos 2400 series, Exynos 2400e in this market.

## 2. CPU — the clusters, from the MIDR (register, not the doc)

`/sys/devices/system/cpu/cpuN/regs/identification/midr_el1`, the Main ID Register:

| core | MIDR | implementer | variant | arch | part | revision | hw max |
|---|---|---|---|---|---|---|---|
| cpu0 (little) | `0x00000000410fd801` | `0x41` ARM | 0x0 | 0xf | **0xd80** | 1 | 1,959,000 |
| cpu4 (mid) | `0x00000000410fd811` | `0x41` ARM | 0x0 | 0xf | **0xd81** | 1 | 2,592,000 |
| cpu7 (high) | `0x00000000410fd811` | `0x41` ARM | 0x0 | 0xf | **0xd81** | 1 | 2,900,000 |
| cpu9 (big) | `0x00000000410fd821` | `0x41` ARM | 0x0 | 0xf | **0xd82** | 1 | 3,110,000 |

Three distinct parts across ten cores: 0xd80 x4 (the 1.959 GHz little cluster), 0xd81 x5
(the 2.592 and 2.900 GHz clusters) and 0xd82 x1 (the single 3.110 GHz core). Cluster
shapes and hardware maxima match the table in `SM-S721B-TUNING.md` §3 exactly.

### REFUTED: the big core is not a Cortex-X3

`SM-S721B-TUNING.md` §3 line 28 and §4 line 54 say the big core is a **Cortex-X3**, and
derive it from a measured multiply latency. The register says PartNum **0xd82**, and the
feature line settles the generation independently:

```
/proc/cpuinfo Features:
  fp asimd ... sha512 sve asimdfhm ... sve2 sveaes svepmull svebitperm
  svesha3 svesm4 flagm2 frint svei8mm svebf16 i8mm bf16 dgh bti ecv afp wfxt
```

`sve2`, `svei8mm`, `svebf16` and `bf16` are **ARMv9.2** features. Cortex-X3 and A715 are
ARMv9.0 and do not implement SVE2. So the big core is an ARMv9.2 core of the
A520/A720/X4 family, and with part 0xd82 on the single 3.110 GHz core it is a
**Cortex-X4**; the 0xd81 pair are **Cortex-A720** and the 0xd80 quad is
**Cortex-A520**.

The tuning doc's latency measurement was not wrong; the *name* inferred from it was.
A latency number is weaker evidence than the Main ID Register, which is exactly the
"prefer the independent anchor" rule from `DECIPHERING-PACKED-SETTINGS.md` applied to
silicon instead of to a settings blob.

EXTERNALLY VERIFIED 2026-12-02 from the kernel's own table (`arch/arm64/include/asm/cputype.h`, fetched from the raw mirror — see section 6): `ARM_CPU_PART_CORTEX_A520 0xD80`, `ARM_CPU_PART_CORTEX_A720 0xD81`, `ARM_CPU_PART_CORTEX_X4 0xD82`, and `ARM_CPU_PART_CORTEX_X3 0xD4E`. So the three MIDR parts on this device are A520 (x4), A720 (x5) and X4 (x1), and the doc's X3 claim is refuted by two independent authorities: the register on the device and the kernel's part table.

**Correction recorded rather than silently fixed:** the doc's cluster table should read
Cortex-X4 / A720 / A520, and its §4 "Cortex-X3's multiply latency" sentence should cite
X4.

## 3. The AArch64 ABI, live

| property | value |
|---|---|
| `getconf LONG_BIT` | **64** |
| `/system/bin/toybox` ELF class | **ELF64** |
| `getconf PAGE_SIZE` | **4096** |
| `CPU architecture` (`/proc/cpuinfo`) | **8** (ARMv8-A lineage) |
| `CPU implementer` | **0x41 = ARM Ltd** |
| `CPU variant` / `revision` | 0x0 / 1 |

AArch64 is little-endian by definition and this is confirmed only indirectly: the ELF
class probe returns ELF64 and the auxv I read today is little-endian data, but
`getconf BYTE_ORDER` is **unsupported by toybox** on this build, so endianness is
INFERRED from the ABI rather than probed. Flagging that rather than asserting it.

## 4. The CPU cap moved again — third measurement

Today at ~12:45Z all three clusters read `scaling_max_freq = 1440000` (1.44 GHz). Now:

| cluster | cpuinfo_max | scaling_max (now) | ratio |
|---|---|---|---|
| cpu0 | 1,959,000 | **1,632,000 (1.632 GHz)** | 83.3% |
| cpu4 | 2,592,000 | **1,728,000 (1.728 GHz)** | 66.7% |
| cpu7 | 2,900,000 | **1,728,000 (1.728 GHz)** | 59.6% |

So the observed ceiling is **1.44 → 1.632 / 1.728 GHz within about four hours**, with no
action taken. This confirms the caveat in the queued draft
`gh_contribute/drafts/proot-distro-567.md` ("the ceiling moves: it is a vendor performance
policy, not a fixed clock") with a third data point, and it settles the public-site
question conclusively:

- the site's **1.536 GHz** is neither the morning nor the current value;
- the draft's percentages (78/59/53%) are stale for 1536 **and** for anything else;
- **any recorded cap value is a timestamped sample, never a fact.** The correct statement
  on a public page is the range and the mechanism, not a number.

## 5. The rest of the spec (verified earlier today, unchanged)

| | |
|---|---|
| RAM | 7,397,724 kB total (~7.06 GiB) |
| zram | 6 GiB, `lzo-rle`, `mem_limit` unreadable (uncapped) |
| display | 1080 x 2340, **71.0 x 154.0 mm**, 386 ppi, only 120 Hz and 60 Hz modes exist |
| storage | `/data` 224G total, ~34-37G free (84-85% used) |
| boot | `verifiedbootstate=green`, `flash.locked=1`, `vbmeta.device_state=locked`, `warranty_bit=0` |
| verity | `ro.config.dmverity=G`, `veritymode=enforcing` |
| SELinux | **Enforcing** |
| keystore | `ro.hardware.keystore=mdfpp`, `keystore_desede=true`, `strongbox_keystore=300` |
| secure element | **eSE1** off-host (Wallet, Digital Key, Samsung Pay APDU services) |
| battery (live) | 17% charging on AC, health good, 43.1 C |
| GPU | **UNCHARACTERIZED / INCONCLUSIVE** — no readable benchmark interface found |

## Evidence tags

- **VERIFIED** (2026-12-02, live read-only): all `getprop` values above; the four MIDR
  values and their decoded fields; the `Features` line; `LONG_BIT` 64, ELF64, PAGE_SIZE
  4096, `architecture: 8`; the three cluster maxima and the new caps; battery; display
  modes; boot/verity/keystore posture.
- **REFUTED:** "Cortex-X3" for the big core (MIDR part 0xd82 + ARMv9.2 SVE2/BF16
  features).
- **DEFECT (doc drift):** `SM-S721B-TUNING.md` §3/§4 core names; also its 1.44 GHz cap,
  valid only as a timestamped sample.
- **INFERRED, not probed:** little-endianness (`getconf BYTE_ORDER` unsupported by
  toybox). The A520/A720/X4 name mapping is **now VERIFIED externally** via section 6
  (kernel `cputype.h`: A520=0xD80, A720=0xD81, X4=0xD82), no longer inference.
- **INCONCLUSIVE:** GPU capability; whether the cap's drift is load- or policy-driven
  (no second reading yet to correlate).
- **NOT CHECKED:** L1/L2/L3 cache sizes and `cpuid`-style cache geometry (the
  `Features` line includes `dcpop`/`dcpodp`, implying DCache-local maintenance, but no
  size was read).
## 5b. Cluster topology, from the device tree (independent of the MIDR)

`/proc/device-tree/cpus/cpu-map/` enumerates the clusters Samsung actually declares:

```
cluster0: core0 core1 core2 core3      -> 4 cores
cluster1: core0 core1 core2            -> 3 cores
cluster2: core0 core1                  -> 2 cores
cluster3: core0                        -> 1 core
```

That is the **4 / 3 / 2 / 1** split, and it corroborates the MIDR counts exactly
(0xd80 x 4, 0xd81 x 3+2 = 5, 0xd82 x 1). Three independent sources now agree on the
topology: the device tree, the MIDR part numbers, and the per-cluster hardware maxima.

The vendor core **names** are NOT readable: on every CPU node, `name`, `compatible` and
`capacity-dmips-mhz` all return empty for uid 2000 (the properties are listed as present
in the node directory, so this is a read-permission limit on their values, not a missing
property). So the A520 / A720 / X4 names were **inferred** from ARM part numbers plus
the ARMv9.2 feature set when first written — and that inference was then CONFIRMED
externally in section 6, so the names now stand on evidence rather than on reasoning.


## 6. How the part numbers were verified externally (the web route, measured)

The claim in section 2 was originally marked INFERRED. To close it, the ARM part table was
fetched from outside the device. Which routes work, measured today:

| route | result |
|---|---|
| `webfetch` on `git.kernel.org` | **BLOCKED** — behind Anubis proof-of-work ("Making sure you're not a bot") |
| `curl` on `raw.githubusercontent.com/torvalds/linux/master/arch/arm64/include/asm/cputype.h` | **WORKED** — 17,349 bytes, the authoritative table |
| library base `/api/find?q=arm64 cputype.h MIDR 0xd82 Cortex-X4` (Bing) | returned but **useless** — three Hitman: Blood Money results. This is the documented Bing padding behaviour in F-083: it pads nonsense queries with related hits, so a result count is never evidence that something exists |
| `webfetch` on other hosts | not exercised |

So the working rule for this lab is: **raw.githubusercontent for source-of-truth files,
`gh api` / `glab api` for repository facts, and never a search-engine result count as
evidence.** The Bing derail is not a failed search engine — it is F-083 behaving exactly as
recorded, and treating its 3 results as "the information does not exist" would have been
the error.

Values fetched and used: `ARM_CPU_PART_CORTEX_A520 0xD80`,
`ARM_CPU_PART_CORTEX_A720 0xD81`, `ARM_CPU_PART_CORTEX_X4 0xD82`,
`ARM_CPU_PART_CORTEX_X3 0xD4E`, `ARM_CPU_PART_CORTEX_A715 0xD4D`,
`ARM_CPU_PART_CORTEX_A510 0xD46`. Saved to `/tmp/opencode/cputype.h`.
