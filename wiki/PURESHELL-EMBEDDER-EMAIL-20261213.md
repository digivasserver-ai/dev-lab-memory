# PureShell embedder email (2026-12-13)

Versioned draft. Supersedes the cold-email section in `PURESHELL-ONE-PAGER-20261213.md`.
Cites tags, not commit hashes — re-copy hashes from `git ls-remote` immediately before
sending if a hash is ever needed. Tags `v1.2.0-rc1` and `v1.2.0-rc2` are frozen;
future state gets `rc3`, never a moved tag.

Subject: Apache-2.0 Android shell layer with an authenticated control API (no GPL)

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

## Send-time checklist

- [ ] Re-copy any hash from `git ls-remote` at send time; do not trust this file's prose hashes (there are none by design).
- [ ] Confirm both repos still public and tags still resolve (`git ls-remote <url> 'refs/tags/v1.2.0-*'`).
- [ ] Fill `<name>` with a named technical contact.
- [ ] Signature name line: replace handle with human name when supplied (declaration amend pending).
