# Why the malicious-shape binaries were evaded (2026-12-02)

**Owner's observation:** *"that's the thing though, all malicious attacks were evaded"* —
made after the sweep found 19 loadable kernel modules, two of them
`sys_call_table`-patching LKMs, plus a guardrail-stripped OpenCode fork on the same
device. The observation is correct, and the reason is not luck: **it is the stack this
whole session spent measuring.**

## The chain, verified live

```
flash.locked          = 1            vbmeta.device_state = locked
verifiedbootstate     = green        ro.config.dmverity = G   veritymode = enforcing
SELinux               = Enforcing
su                    = absent       uid = 2000 (shell)
/proc/kallsyms        = Permission denied
/dev/mem              = No such file or directory
/proc/kcore           = No such file or directory
warranty_bit          = 0
adb_enabled           = 1
rampart_blocked_usb_data_transfer (live key) = null  → ABSENT = not enforced
```

## Each attack shape, and the specific wall that stopped it

| shape present | wall | why it holds |
|---|---|---|
| `kernelpatch-lkm` "patch sys_call_table" ×2 | **vermagic mismatch** | the loader string-matches `5.10.252` / `6.18.32` against `6.1.162-android14-11`; a patch-level difference is still a difference |
| same, on a matching kernel | **no root** | `su` absent at six device paths, uid 2000, three root managers inert |
| same, with root | **bootloader locked** | `flash.locked=1`, `vbmeta=locked` — no modified boot image can be flashed to insmod at boot |
| same, with an unlocked bootloader | **warranty_bit** | unlocking flips it 0→1 and trips Knox — visible, not silent |
| kernel-memory read (`/proc/kcore`, `/dev/mem`) | **compiled out / absent** | `# CONFIG_PROC_KCORE is not set`; the interfaces do not exist |
| `/proc/kallsyms`, `/proc/iomem` | **SELinux** | denied to `u:r:shell:s0` despite `CONFIG_KALLSYMS_ALL=y` |
| userspace → kernel state | **TTBR0/TTBR1 + PAN** | 39-bit split, `CONFIG_ARM64_SW_TTBR0_PAN=y`; the kernel is in a table TTBR0 has no mapping for |
| malicious code in `/sdcard` | **no execution from shared storage** | Android does not exec from `/sdcard`; an app would have to load it, and each app is its own uid |
| guardrail-stripped OpenCode | **inert** | 635 MB of source, not a running process; the guardrails it strips are in its own code, not this device's |
| tampered system partition | **dm-verity** | enforcing; a modified `/system` fails verification |

**The point: the walls are independent, and any one of them suffices for the module
case.** An attacker here needs three independent breaks — unlock the bootloader, obtain
root, *and* match vermagic — and each is individually a stop. That is what defense in depth
actually means, demonstrated rather than asserted.

## The two preconditions that remain, and both are visible

Nothing was "evaded by accident," and nothing here is a claim that the device is
unattackable. The two things that would change the picture are both observable right now:

- **`adb_enabled=1`** — a connected cable is an active attack surface; with a
  policy-locked Auto Blocker the stored `BLOCK_USB_DATA_TRANSFER` bit is armed (live key
  `null` = configured-but-not-enforced), so enabling Auto Blocker would re-block it.
- **`warranty_bit=0`** — the honest counter. An OEM unlock moves it to 1, trips Knox, and
  removes wall 3 above. That is a decision an owner makes deliberately; it is not something
  an attacker does remotely.

## Honest limits of this claim

- **Evaded ≠ impossible.** This shows the shapes present were inert and why. It does not
  show that no attack could ever work, and it does not cover malware that never touches
  the kernel — an app-level credential stealer needs none of these walls.
- **Not a claim about the guardrail-stripped fork's *intent*.** It is inert as a binary;
  whether it was cloned as RE material or as a tool is the owner's call, and it is 635 MB
  of the disk either way.
- **The LKM finding is only as current as the sweep.** 19 files at one moment; `/sdcard`
  is user-writable and the count can change.

## The synthesis

This session was titled *AArch64 boundary state disclosure*, and this is what the boundary
bought. Nine different measurements across today — verified boot, dm-verity, SELinux,
the 39-bit split, PAN, no root, kcore compiled out, vermagic matching, no exec from shared
storage — each independently closes a class. The rootkit-shaped files on this device are
not defeated by detection or by a cleaner that found them. **They are defeated by a locked
bootloader, an exact-string kernel, and a kernel whose dangerous interfaces were compiled
out before the attack was written.**

That is a stronger result than "we found and removed malicious software," because it does
not depend on having found it.

## Evidence tags

- **VERIFIED** (2026-12-02, live on `r12s`): every value in the chain block · the
  vermagic-mismatch arithmetic · `su` absent at six paths · `rampart_blocked_usb_data_transfer`
  reading `null` against the stored `1`.
- **RECORDED:** the 19 `.ko` locations and their projects (`kernelpatch-lkm`,
  Hybrid-Mount `nuke-*`/`hybridmount-*`) from `wiki/SECRET-BINARY-SWEEP-20261202.md`.
- **UNVERIFIED:** whether any malware has *ever* run on this device outside these
  shapes — out of scope for a read-only audit, and not claimable either way.
- **NOT CLAIMED:** that the device is secure. Only that these shapes were inert, for these
  reasons, measured live.