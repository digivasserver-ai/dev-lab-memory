# PureShell vision — as stated vs as evidence-scoped (2026-12-19)

The owner's vision statement is **chat-only** (2026-12-19): a grep for "neanderthal",
"fully universal", "any computing system", "mobile versions of" across INBOX.md, the whole
wiki, and the pureshell docs returned **zero hits**. The nearest record artifact is the
owner's seed question in `PURESHELL-WINDOWS-AND-OS-CHOOSER-ASSESSMENT-20261219.md`
("is pureshell a candidate to build a windows OS version and adapt a interchangeable os
feature to choose to run it instead?"). This doc records the vision as stated, the
decomposition reviewed against the record, and the evidence-scoped version that survives a
skeptical reader.

**Epistemic status of the two texts in this file — do not conflate:**
- **The vision as stated** (section below) = OWNER/chat — an unverified aspiration; it is
  recorded here as the owner's words, NOT as a claim of the record.
- **The evidence-scoped version** (section below) = the version the RECORD carries — every
  sentence in it is backed by a pointer to verified evidence, and its scope words ("today",
  "fixture-level", "portable substrate with a measured wedge") are part of the claim.
The decomposition section between them is the review's analysis, checked against the record.

## The vision as stated (OWNER, chat — RECORDED, not a doc claim)

- "Android is a neanderthal that evolved" — the hardware outgrew the software/policy model.
- PureShell is a wedge that opens the blocked capability without root or bootloader unlock.
- "Microsoft, Red Hat, open source get mobile versions of operating systems."
- "Almost fully universal, pure shell, any computing system."

## The decomposition (review, checked against the record)

**A. Hardware > policy model — roughly true.** Silicon/kernel/scheduler are modern (Exynos
2400, hardware virtualization present in silicon); the policy layer is conservative BY
DESIGN (SELinux domains, verifiedbootstate=green, no second-OS slot, /dev/kvm denied). The
capability gap is policy, not silicon — that is Android's security model working, not a
bug. The gap being policy-shaped is what makes a wedge possible at all.

**B. "The code is blocking it" — partially verified, and the verified part is the key.**
The measured policy map is narrower than "Android can't run native code": file-exec from
app storage is DENIED, but anonymous PROT_EXEC mmap + direct call is OPEN in
untrusted_app_34 (VERIFIED 2026-12-19, r12s; in-process PE `pe_run=0 exit=42`, no crash).
The block is "no file-exec", and anonymous exec-mmap is the door. This is the hard-to-fake
piece of the whole vision.

**C. "Mobile versions of operating systems" — the vision leap; the record does not carry
it.** The honest ladder: (1) today — fixture-level native PE execution in three domains +
the measured map; (2) stub-DLL slice — narrow, lab-ours, cost scales with the target app's
API surface; (3) Wine-as-ELF — the real Windows-app compatibility story, borrowed Win32
surface, project-scale, behind the aarch64-Wine packaging gate (verified absent from local
repos); (4) Windows itself on the phone — CLOSED by walls (locked bootloader, no WoA path
for Exynos, KVM denied, no root). PureShell provides the **application layer, not the OS
layer**. "Mobile versions of operating systems" requires a boot path or a container/VM path;
neither exists and neither is PureShell's.

**D. "Universal / any computing system" — simultaneously the strongest and weakest
sentence.** Strong: deliberately POSIX-conformant, 4-ABI, differential-tested against dash,
shell+loader arch-agnostic by design. Weak today: the loader is arm64-only with no
imports/relocations/DLLs; the shell is verified on Android + host, not "any computing
system". The right word for today: **"portable substrate with a measured Android wedge."**

## What the vision gets right (concessions the review made, all record-backed)

- The wedge is real and measured (B above) — a genuine capability discovery with the
  mechanism explained, not just observed.
- The no-root framing is the right constraint: root would make this trivial and
  unshippable; the value is "works within the stock security model."
- Shell-first is strategically sound: the POSIX shell is the substrate every other tool
  assumes; 34/34 conformance + 29/29 differential + the trap model are the right investment.
- The verification culture is the differentiator, not the code: every claim carrying a hash,
  a run, or a tag is the moat for a solo-dev infrastructure pitch.

## The evidence-scoped version (EVIDENCE-SCOPED — the version the record carries)

> Android's hardware has outgrown its policy model: the silicon can run native code the OS
> refuses to exec from files, but anonymous exec-mmap in the app domain is open — a measured
> wedge. PureShell is a from-scratch POSIX shell plus a native ARM64 PE loader that uses
> that wedge to run Windows-format binaries on stock Android with no root, no bootloader
> unlock, and no second-OS slot. Today that's fixture-level PE execution in three domains,
> a correct shell (34/34 conformance, 29/29 differential), and a four-ABI fingerprint-verified
> build record. The route from here is a stub-DLL capability slice (ours, narrow) or
> Wine-as-ELF (borrowed Win32 surface, project-scale) — and the long-term ambition is a
> portable substrate that lets mobile Linux/Android environments run Windows-format
> software, as a component inside Microsoft/Red Hat/open-source mobile offerings rather
> than as a replacement OS.

## The fork, made explicit (the review's point 4)

The vision sentence "runs Windows apps" **implicitly chooses the Wine rung** — stub-DLL is a
narrower slice (target-app-defined API surface), Wine-or-equivalent is what "runs Windows
apps" at compatibility scale requires. The vision should not outrun the decision: when the
fork is made, the public wording follows the chosen rung, and the scoped version above is
the wording that survives either choice.

## Evidence pointers (all in the record)

- Wedge + policy map: `wiki/E2E-NATIVE-ARM64-PE-ON-DEVICE-20261219.md` (VERIFIED 2026-12-19).
- Shell correctness + build record: `provenance/PROVENANCE-SHELL.md` batch-2/3 sections,
  commit `f2da18c`; `docs/REPRODUCIBILITY.md` (Phase-2 criterion met for the shell).
- Walls (boot path): `PURESHELL-WINDOWS-AND-OS-CHOOSER-ASSESSMENT-20261219.md`.
- Wine route + package reality: `PURESHELL-WINE-ELF-PATH-20261219.md`.

## Not done (owner/PR surface, by design)

The public brand copy (`/root/pureshell/docs/brand.md`, the landing page) was **not**
modified — putting the scoped version on a public surface is an owner/PR-manager decision
(public-voice rules apply). When approved, it is a one-line follow-up; the scoped paragraph
above is the wording ready for it.
