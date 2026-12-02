# Memory-snoop claim audit — what this device actually supports (2026-12-02)

**Purpose.** A long prior conversation built a vendor pitch on three premises:
(1) a "60-state F-ID architectural boundary matrix" dataset that is "in-set",
(2) an "unprivileged, non-rooted read of architectural state at the AArch64
translation boundary", (3) the Red Hat community post proposing a ~400 ms delay
after a process opens a memory object as the mitigation. This doc records what
was re-verified on the lab phone today, so the claim is never argued from
memory again.

Status: **all device work read-only. No device state changed. No disclosure sent.**

---

## 1. The Red Hat post's premise does not exist on this device — VERIFIED

`dd if=/proc/kcore` is the example in the post. On `r12s` there is no
`/proc/kcore` to open, at either layer:

| layer | `/proc/kcore` | evidence |
|---|---|---|
| proot (this shell) | absent | `ls -l /proc/kcore` → `No such file or directory` |
| device, uid 2000 (`adb shell`) | absent | same error |

Cause, VERIFIED from the device's own kernel config:

```
CONFIG_ARCH_PROC_KCORE_TEXT=y
# CONFIG_PROC_KCORE is not set
```

The interface is **compiled out**, not permission-gated. There is therefore no
open, no 400 ms window, and nothing for a delay to protect. `/dev/mem` and
`/dev/kmem` are also absent.

Repro:
```
/root/adb_main.sh shell 'ls -l /proc/kcore; zcat /proc/config.gz | grep -i PROC_KCORE; ls -l /dev/mem /dev/kmem'
```

This confirms and dates-forward `wiki/PROC-KCORE-PROOT-ANDROID-PROBE.md`
(2026-11-29). **The post is context, not evidence, and it is not even
applicable context here** — the argument "this device has a kcore snooping
problem" is REFUTED by the kernel config.

## 2. What is actually readable — and why it is not a leak — VERIFIED

| file | proot | device uid 2000 | classification |
|---|---|---|---|
| `/proc/self/auxv` | READABLE | READABLE | documented ABI (AT_HWCAP/AT_HWCAP2 …) |
| `/proc/cpuinfo` | READABLE | READABLE | documented ABI |
| `/proc/self/maps` | READABLE | — | own-process only |
| `/proc/kallsyms` | **DENIED** | **DENIED** | symbol addresses hidden |
| `/proc/kcore` | DENIED (absent) | DENIED (absent) | compiled out |
| `/proc/kmsg` | DENIED | — | denied |

`/proc` is mounted `gid=3009,hidepid=invisible`; the shell uid is in group 3009
and *still* cannot read `/proc/kallsyms`.

The only "architectural state" an unprivileged process can read here is
`AT_HWCAP`/`AT_HWCAP2` and `/proc/cpuinfo` — the kernel's **published feature
ABI**, defined in `Documentation/arch/arm64/elf_hwcaps.rst`. It is a bitfield
advertising which optional instructions exist. It is not translation-table
state, not page-table state, not TTBR/TCR/SCTLR, and not a cross-process read.
**Reading it is by design and is not a vulnerability class.** Any claim that
this constitutes an "unprivileged read at the AArch64 translation boundary"
is UNSUPPORTED — no artifact in this lab demonstrates otherwise.

## 3. The "in-set 60-state F-ID dataset" — NOT FOUND

A bounded search of `wiki/`, the memory-repo top-level docs, and
`/root/skimatic_sandbox` for `F-ID`, `60-state`, `boundary state`,
`translation boundary` returned **no artifact**.

A full sweep of `/root/dev-lab-memory`, `/root/artifacts` and `/tmp/opencode`
completed 2026-12-02. It returned 16 hits, **every one a binary or unrelated
text false positive**: 4 APKs, 4 `.dex`, a `.proto`, a logcat, two ROM images,
an N64 ROM, a screenshot JPG and one vendor-SDK `.java`. The matches are
substring collisions inside compiled/binary payloads (e.g. `F-ID` inside a
build tag, `LAIMIFD` inside a ROM filename) — not records.

**Conclusion: there is no dataset file, no labelled state-transition set, no
schema, anywhere in the lab's stores.** The claim is not "not yet written down";
it is absent.

- `/root/skimatic_sandbox/` — a **userspace simulation** of the delay-veto idea,
  stdlib only, 9/9 tests PASS, re-run 2026-12-02. Its own README states:
  *"This is a simulation, not a device capability. It does not touch
  /proc/kcore, the phone, or any real kernel hook."*
- `GTM-AND-ADOPTION-COST.md` in the same repo — recorded external advice.

So the honest position is: **the PoC that would make the claim reportable does
not exist yet.** The dataset is not "in-set"; it is not on disk.

## 4. What the sandbox does prove (and its boundary)

1. A delay **without** a veto does not block an unauthorized read — it only
   slows it. The article's "delay provides time to detect and block" holds only
   if something actually blocks.
2. A delay **with** a veto authority that denies inside the window does block.
3. It is userspace simulation: parallel opens or a bypass of the hook are out of
   scope. A real solve is a kernel LSM/audit hook with enforceable deny — or, as
   on this device, making the object not exist at all.

The general delay-veto claim remains INCONCLUSIVE for systems that *do* build
kcore (not testable here).

## 5. Consequences for the disclosure strategy

- Do not cite the Red Hat post as evidence of a finding on this device: the
  object it protects is not present.
- Do not describe a "proprietary labelled dataset" to a vendor. It does not
  exist. Describing it would be a false statement to a counterparty.
- The gap that must close first is a **reproduction**: a minimal, repeatable
  demonstration on `r12s` of an unprivileged read of state that the design says
  should be unreadable. Nothing in the current record is that.
- `/proc/kallsyms` denial + `hidepid=invisible` + green verified boot + locked
  vbmeta are the device-side reasons a cross-process memory read is not
  available to an app or to the shell uid here.

## 6. Evidence tags

- VERIFIED (2026-12-02, commands above): kcore absent both layers; config
  compiled out; /dev/mem, /dev/kmem absent; kallsyms denied both layers;
  hidepid=invisible; auxv/cpuinfo readable; sandbox 9/9 PASS.
- RECORDED: prior conversation's dataset/pitch language (not an artifact).
- INCONCLUSIVE: whether the sandbox's delay-veto would hold on a kernel that
  builds kcore — untestable on this device.
- DEFECT (claim-level): "unprivileged AArch64 translation-boundary read" and
  "60-state F-ID dataset in-set" are both unsupported by anything on disk.
