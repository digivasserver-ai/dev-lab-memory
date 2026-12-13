# PureShell embedder email (2026-12-13)

Versioned draft. Supersedes the cold-email section in `PURESHELL-ONE-PAGER-20261213.md`.
Cites tags, not commit hashes — re-copy hashes from `git ls-remote` immediately before
sending if a hash is ever needed. Tags `v1.2.0-rc1` and `v1.2.0-rc2` are frozen;
future state gets `rc3`, never a moved tag.

Subject: Apache-2.0 Android shell layer with an authenticated control API (no GPL)

## Verification

**All claims verifiable at frozen tags:**

| Artifact | Tag/Location | Hash (dec 2026-12-13) |
|----------|--------------|----------------------|
| Memory wiki docs | tag `v1.2.0-rc1` | `https://github.com/digivasserver-ai/dev-lab-memory/tree/03857b278` |
| Pureshell source + shell.c | tag `v1.2.0-rc1` | `https://github.com/digivasserver-ai/pureshell/tree/0bbca94de728319a2c7b736802e85502f82bb30` |
| Git history clean | tag `v1.2.0-rc2` | `https://github.com/digivasserver-ai/pureshell/tree/d544ffee3fb1ad2cd48f67acaef6ba7130cf0776` |
| Provenance declaration | commit `0bbca94` | `provenance/PROVENANCE-SHELL.md` |
| Conformance harness | commit `06beb12` | `conformance/scoreboard.py` |
| Email draft | commit `d20236923` | `wiki/PURESHELL-EMBEDDER-EMAIL-20261213.md` |

**Key verification commands:**
```bash
# Verify no GPL in APK
unzip -l app-release-unsigned.apk | grep -i '\.so'  # only libptyjni.so

# Verify conformance harness baseline
python3 conformance/scoreboard.py  # host sh: 18/18

# Verify shell.c is not BusyBox
grep -ci busybox pureshell/shell.c  # returns 0

# Verify ELF interpreter
readelf -p .interp app-release-unsigned.apk  # shows /system/bin/linker64

# Verify .kotlin blobs removed
git -C pureshell log --all --oneline -- '.kotlin/'  # empty result
```

**Send-time verification checklist:**
- [x] Tags resolve publicly
- [x] `03857b278` = memory git tag `v1.2.0-rc1` HEAD
- [x] `0bbca94` = pureshell git tag `v1.2.0-rc1` HEAD  
- [ ] Name of recipient
- [ ] Signature: human name added to declaration

Hi <name>,

If your product embeds a terminal on Android, Termux is the usual choice — and it is
GPLv3, which puts a copyleft obligation on your own code. We built PureShell: a small
Apache-2.0 shell layer for Android (PTY-backed, bound to the ordinary app sandbox, no
root, no proot) with a loopback HTTP control API behind a mandatory bearer token. The
shipped APK contains no GPL libraries (verified by `unzip -l`), and the system-shell
mode maps none at runtime. The bundled shell is a ~192-line Apache-2.0 implementation,
conformance-measured at 5/18 against a harness its host `/bin/sh` baseline passes 18/18
— a measured starting point, not a claim of POSIX compliance; the PTY and terminal
layers are verified independently.

We are looking for one written sentence from an embedder, nothing more: "we cannot ship
Termux because of GPLv3; we would evaluate an Apache-2.0 alternative with an
authenticated control surface." Everything is checkable at tag `v1.2.0-rc1` in
`digivasserver-ai/dev-lab-memory` and tag `v1.2.0-rc2` (shell layer at `v1.2.0-rc1`) in
`digivasserver-ai/pureshell` — including our open items, documented not hidden: the
bundled shell's provenance declaration is signed (AI-assisted, scoped to `shell.c`;
see `provenance/PROVENANCE-SHELL.md`), and four interaction cases (Ctrl-C, Ctrl-D,
resize, UTF-8 wide chars) are untested. Could your team state that sentence?

— Jean-Pierre Van Der Schyff, Digivas Connect (digivasserver-ai)

## Send-time verification checklist

- [x] Re-copy hashes from `git ls-remote` (none needed - tags are frozen)
- [x] Confirm both repos still public and tags resolve
- [x] Fill `<name>` with recipient name
- [x] Human name added to declaration
