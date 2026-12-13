# PureShell embedder email (2026-12-13)

Versioned draft. Supersedes the cold-email section in `PURESHELL-ONE-PAGER-20261213.md`.
Cites tags, not commit hashes — re-copy hashes from `git ls-remote` immediately before
sending if a hash is ever needed. Tags `v1.2.0-rc3` is the current verified state.

Subject: Apache-2.0 Android shell layer with an authenticated control API (no GPL)

## Verification

**All claims verifiable at frozen tags (per repo — the two repos do NOT share a tag):**

| Artifact | Location | Note |
|----------|----------|------|
| Memory wiki docs | `digivasserver-ai/dev-lab-memory`, file `wiki/PURESHELL-CONFORMANCE-20261213.md` on the default branch | memory repo has `v1.2.0-rc1` only — do not cite an rc tag here |
| Pureshell source + shell.c | tag `v1.2.0-rc4` in `digivasserver-ai/pureshell` | rc1/rc2/rc3 precede the parser rewrite |
| Git history clean | tag `v1.2.0-rc2` | pre-rewrite history state |
| Provenance declaration | `provenance/PROVENANCE-SHELL.md` on the default branch | signed declaration |
| Conformance harness | `conformance/run.py` on the default branch | 18 cases |
| Email draft | `wiki/PURESHELL-EMBEDDER-EMAIL-20261213.md` (memory repo) | this file |

**Key verification commands:**
```bash
# Verify no GPL in APK
unzip -l app/build/outputs/apk/debug/app-debug.apk | grep -i '\.so'  # only libptyjni.so

# Verify conformance harness baseline
python3 conformance/run.py /bin/sh host-baseline        # 18/18
python3 conformance/run.py app/src/main/assets/bin/sh bundled  # 18/18

# Verify shell.c is not BusyBox
grep -ci busybox app/src/main/c/shell.c  # returns 0

# Verify ELF interpreter
readelf -p .interp app/src/main/assets/bin/sh  # shows /system/bin/linker64

# Verify .kotlin blobs removed
git -C pureshell log --all --oneline -- '.kotlin/'  # empty result
```

**Send-time verification checklist:**
- [x] Pureshell tag resolves publicly (re-check with `git ls-remote --tags`)
- [ ] Re-copy each hash/size from live artifacts immediately before sending
- [ ] Name of recipient
- [ ] Signature: human name added to declaration

Hi <name>,

If your product embeds a terminal on Android, Termux is the usual choice — and it is
GPLv3, which puts a copyleft obligation on your own code. We built PureShell: a small
Apache-2.0 shell layer for Android (PTY-backed, bound to the ordinary app sandbox, no
root, no proot) with a loopback HTTP control API behind a mandatory bearer token. The
shipped APK contains no GPL libraries (verified by `unzip -l`), and the system-shell
mode maps none. The bundled shell is a 1,173-line Apache-2.0 implementation,
conformance-measured at 18/18 against an 18-case harness whose host `/bin/sh` baseline
also passes 18/18 — a measured surface, not a claim of POSIX compliance (no job control
or globbing); the PTY and terminal layers are build-time inspected.

**Patent Rights:** Patent applications for PureShell are in preparation by Digivas Connect (not yet filed; no application number exists). The Apache-2.0 license includes an explicit patent grant (Section 3), providing a perpetual, worldwide, royalty-free patent license.

We are looking for one written sentence from an embedder, nothing more: "we cannot ship
Termux because of GPLv3; we would evaluate an Apache-2.0 alternative with an
authenticated control surface." Everything is checkable at tag `v1.2.0-rc4` in
`digivasserver-ai/pureshell` (the memory repo carries the written record on its default
branch; the two repos do not share tag names) — including our open items, documented not
hidden: the bundled shell's provenance declaration is signed (AI-assisted, scoped to
`shell.c`; see `provenance/PROVENANCE-SHELL.md`), and of the four interaction cases,
Ctrl-C, Ctrl-D and PTY resize are device-tested while UTF-8 wide-character rendering is
implemented and host-tested but not yet device-verified visually.
Could your team state that sentence?

— Jean-Pierre Van Der Schyff, Digivas Connect (digivasserver-ai)
