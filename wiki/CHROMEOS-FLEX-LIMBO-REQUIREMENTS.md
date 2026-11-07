# ChromeOS Flex (reven) — requirements to run it IN THIS LAB

Built 2026-11-07 (session: morning init + chromeos triage).
Owner doc for: "can this lab run a full working ChromeOS?"
Everything below is tagged **VERIFIED** (command re-run today) / **RECORDED**
(Google's published spec, fetched today) / **INFERRED** (stated as an estimate,
not a measurement). Per MEMORY F-012 no number is asserted without its source.

---

## 0. What we are trying to run

VERIFIED this session (`unzip -t` + CRC32 compare of both copies):

| fact | value |
|---|---|
| image | `chromeos_16868.5.0_reven_recovery_dev-channel_RevenMPKeys-v11.bin` |
| size | 9 523 261 952 B = **8.87 GiB** (also identical as `.zip`, 1 357 486 009 B = 1.26 GiB) |
| CRC32 | `37dc53a7` — extracted copy byte-identical to the zip entry |
| board | **reven** = the ChromeOS Flex board (RECORDED: Google's `overlay-reven` says *"amd64 board for generic PC hardware … the public part of ChromeOS Flex"*) |
| channel | **dev** (VERIFIED: `USE=login_enable_crosh_sudo emerge-$BOARD` embedded in the image) |
| arch | **x86-64** (VERIFIED: x86 boot code in sector 0 + `EFI-SYSTEM` partition) |
| layout | GPT: STATE 6.45G, ROOT-A 2.52G, KERN-A/B/C, OEM, RWFW, EFI-SYSTEM 0.27G |

It is a **full disk image**, not an ISO — it boots like a USB stick / internal disk.

---

## 1. ChromeOS Flex official requirements (RECORDED — fetched 2026-11-07 from
support.google.com/chromeosflex/answer/11552529)

- Architecture: **Intel or AMD x86-64-bit compatible device**
- **RAM: 4 GB**
- **Internal storage: 16 GB**
- Bootable from USB drive
- BIOS with full administrator access
- Not supported: Intel/AMD **2012 and earlier**; Nvidia **2014 and earlier**
- Google guarantees nothing on non-certified models

Plus Flex reality (not a requirement but decisive): **no Android app support**.

---

## 2. Host — what this phone actually has (VERIFIED, `adb_main.sh shell`)

| metric | measured | |
|---|---|---|
| model / device | `SM-S721B` / `r12s` | VERIFIED |
| SoC | `s5e9945` = **Exynos 2400e**, 10-core | VERIFIED (`ro.soc.model`) |
| host ISA | **arm64-v8a** | VERIFIED (`ro.product.cpu.abi`) |
| MemTotal | 7 397 720 kB = **7.06 GiB** | VERIFIED (`/proc/meminfo`) |
| MemAvailable now | 1 846 800 kB = **1.76 GiB** — with 13 lab services + 2 sessions running | VERIFIED |
| free storage | **40 GB** (`/sdcard`, 225G/225G disk) | VERIFIED (`df`) |
| `/dev/kvm` | present, `crw-rw-rw-` | VERIFIED |
| can shell open it? | **Permission denied** — SELinux `kvm_device`, not file mode | VERIFIED 2026-10-06, re-checked today |
| VirtualizationService | absent from `service list` (437 entries) | VERIFIED 2026-10-06 (RECORDED today) |
| AVF / crosvm | absent | RECORDED (`wiki/PURESHELL-ANDROID.md`) |

---

## 3. Emulator — what Limbo provides (VERIFIED)

Installed and live: `com.limbo.emu.main` (+ `.arm` variant), QEMU 5.1.0 based.
Read from the existing VM config `/sdcard/limbo/vms/alpine-x86.json`:

- guests: x86 / x86_64 / ARM / ARM64 / PPC / Sparc → **x86_64 guest supported**
- knobs exposed: `arch`, `machine`, `cpu`, `smp`, `mem`, `boot`, `bios`, `vga`,
  `network` (user/SLIRP), `drives[].interface` (`virtio` | `sata`), `snapshot`
- existing working set: `/sdcard/limbo/vms/`, `/sdcard/limbo/isos/` (Alpine x86,
  49 MB), `/sdcard/limbo/disks/alpine-x86-disk.img` (10 GiB)
- RAM picker seen in the UI: **2 / 3 / 4 / 5 GB** steps

Not available: any hardware acceleration. Limbo runs **QEMU TCG** only.

---

## 4. Requirements matrix (guest → emulator → host)

| # | requirement | Flex needs | this lab offers | verdict |
|---|---|---|---|---|
| R1 | ISA | x86-64 | host arm64; guest x86_64 via TCG | **TIGHT** — works, at an emulation cost |
| R2 | RAM | 4 GB | 7.06 GiB total, 1.76 GiB free *now* | **TIGHT** — needs Android trimmed; 3-3.5 GiB realistic |
| R3 | Storage | 16 GB | 40 GB free, but 10.88 GB already spent on the two image copies | **PASS with a plan** |
| R4 | Boot from a disk | disk/USB boot | Limbo `boot_order` + SeaBIOS over a raw disk file | **PASS** |
| R5 | BIOS access | admin access | Limbo exposes no BIOS UI (SeaBIOS defaults) | **PASS (degenerate)** — no setup changes possible |
| R6 | CPU model | 2013+ Intel/AMD | QEMU `qemu64`, ~2013-era generic | **PASS** |
| R7 | GPU / GL | ChromeOS UI needs GL | Limbo `vga: std` — emulated SVGA, **no 3D, no VirGL** | **RISK — biggest unknown** |
| R8 | Hardware virtualization | (not required, but decisive) | **none, and none possible** | **FAIL — see C1** |
| R9 | Network | for setup | SLIRP user-mode NAT | **PASS** |
| R10 | Display / input | desktop UI | phone touchscreen, 6.7" | **TIGHT** — cramped but functional |

---

## 5. The three decisive constraints

**C1 — the ISA boundary cannot be crossed with hardware acceleration.**
This is the fact that kills the "just enable KVM" hope, and it is worth writing
down because it is the obvious next question: **KVM accelerates only guests of
the SAME instruction set as the host.** An ARM host can hardware-accelerate an
ARM guest, never an x86-64 guest. So even with root + a Samsung sepolicy patch
(releasing `/dev/kvm`), the x86-64 ChromeOS guest stays on TCG. Root buys
nothing here (INFERRED from how KVM works; consistent with the verified
no-VirtualizationService / SELinux-denied state recorded in MEMORY line 62).

**C2 — RAM is a ceiling, not a setting.** Flex wants 4 GiB. The phone has
7.06 GiB *total*, and right now Android is already holding 5.3 GiB (13
supervised services, two opencode sessions). A 4 GiB guest is only reachable by
shutting most of the lab down, and even then the phone will swap hard. 3 GiB is
the honest ceiling → **below Flex's own minimum**.

**C3 — no GL in the guest.** ChromeOS's shell and Chrome need GL. Limbo's `std`
VGA gives none, and Limbo has no VirGL/rendering backend. If the guest cannot
get an EGL context the result is not "slow" but "Chrome may not start" (INFERRED
— this is the one thing that must be measured, see M1).

---

## 6. Plan: measure before committing (acceptance tests)

Do **not** copy the 8.87 GiB image yet. Calibrate first, because the only number
that matters (how slow is x86_64 TCG here) is currently a guess.

**M0 — free the host** *(before any VM run)*
Stop the lab stack so Android stops competing for RAM
(`loop_watchdog.sh --stop`-style; note: Termux-side keepalive re-arms it, so
measure `MemAvailable` immediately after). Target: ≥ 3.5 GiB available.

**M1 — the make-or-break test** *(costs 0 GB: boot the existing 8.87 GiB image
read-only from `/sdcard/Download/` via Limbo, no copy, `snapshot: true`)*
Boot the reven image as a raw disk, x86_64 / qemu64 / 3 GiB / `vga: std`, and
watch for the ChromeOS Flex installer screen.
- **kill criterion:** if the bootloader/installer screen has not appeared within
  **45 minutes**, stop — C1/C3 make the rest pointless and the full guest will be
  worse, not better.
- **pass criterion:** installer screen appears → record the wall-clock, which
  then prices M2/M3 honestly.

**M2 — install** (only after M1 passes) copy the image to
`/sdcard/limbo/disks/chromeos-flex.img` (8.87 GiB) **plus a 6 GiB spare**
so the STATE partition can expand — ChromeOS will not be happy with 0 free.
Install = wipes that disk file; it is a file, so this is reversible.

**M3 — first guest boot** and a real browser page load. If M2+M3 exceed ~1 hour,
the lab's verdict is "boots, unusable" and the effort stops there.

---

## 7. Storage plan (the arithmetic)

| item | GiB |
|---|---|
| already present: zip + extracted `.bin` | 10.13 |
| M2 VM disk (image + 6 GiB spare) | 14.87 |
| **total** | **25.0** of 40 GB free → 15 GB left |
Optional cleanup at any time: the extracted `.bin` can be deleted **after M1**
(the zip reproduces it exactly — CRC32 verified), freeing 8.87 GiB.

---

## 8. Decision

**GO for M0+M1 only** — they cost nothing measurable and answer the two open
questions (C1's real cost, C3's GL question) with a measurement instead of an
estimate. Treat M2/M3 as conditional on M1.

And the honest comparison, stated plainly: the same image on an x86-64 PC is a
**~20 minute job** (write to a 16 GB USB stick, boot, install) and produces a
usable OS. On this phone it is a **demonstration that this phone can emulate a
desktop OS** — not a machine you would use. That is a legitimate thing to want;
it should just be chosen with the real price known.

Related: `wiki/PURESHELL-ANDROID.md` (the KVM/SELinux probes),
`wiki/ANDROID-RE-REFERENCES.md`, MEMORY line 62 (no real kernel without root).
