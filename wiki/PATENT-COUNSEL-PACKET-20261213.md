# Patent counsel packet — PureShell public-disclosure record (2026-12-13)

Purpose: hand counsel a fixed, hash-pinned record of what was already public,
so the South Africa disclosure question can be answered from evidence,
not recollection. Nothing moves after this packet is committed — hashes below
let counsel confirm the blobs are unchanged.

**The public disclosure is the push containing commit `0bbca94`** — that is
the moment the PTY/JNI approach and source became public. The later
signed-name and README commits are subsequent states, not the disclosure
event. This packet records state; it does not characterize patentability
and is not a legal opinion.

**Gate:** no public launch post (HN / Reddit / vendor outreach) until
counsel answers the South Africa disclosure question on this hashed
snapshot — answers to adjacent questions do not clear that gate.

## Repos (both public)
- `digivasserver-ai/pureshell`
- `digivasserver-ai/dev-lab-memory`

## Disclosure-state snapshot: commit `0bbca94` (tag `v1.2.0-rc1`, dereferenced)
Verified 2026-12-13:

| Item | At `0bbca94` |
|------|--------------|
| `provenance/PROVENANCE-SHELL.md` blob (git) | `a10cb9b0ab9b9c29a077a39c7052c7aac625321f` |
| Same file, SHA-256 of content | `c798f2390543e25980547e43ab650dde523429d18a6e6e774091d0ba9a842f4f` |
| Declaration line at that commit | "I, the maintainer operating as digivasserver-ai (Digivas Connect), declare on 2026-12-13…" (**placeholder name — the human name was added in a later commit**) |
| `README.md` | **Did not exist at `0bbca94`** (added later, post-rewrite `95670b4`) |
| PTY/JNI approach described publicly? | Yes — via provenance doc + source (`shell.c`, `ptyjni.c`) in the tree |

Reproduce:
```sh
git -C /root/pureshell rev-parse 0bbca94:provenance/PROVENANCE-SHELL.md
git -C /root/pureshell show 0bbca94:provenance/PROVENANCE-SHELL.md | sha256sum
git -C /root/pureshell show 0bbca94:README.md   # fatal: not in 0bbca94
```

## Current state (for contrast, not the disclosure snapshot)
- Provenance blob now: `5bf346de9edebef532b744c496ab7105343fde7d` (signed
  "Jean-Pierre Van Der Schyff" + patent declaration added later).
- Conformance record `wiki/PURESHELL-CONFORMANCE-20261213.md` is **tracked**
  (`git ls-files` ✓, not ignored) and present on `origin/master`.
  The host `/bin/sh` 18/18 is a harness sanity check only.

## The narrow question for counsel
Does the already-public repo (state at `0bbca94` above) constitute disclosure
that bars a South African provisional/complete application on the PTY/JNI
approach? If so: what exactly is already disclosed vs. what remains novel
and claimable? South Africa has no general applicant grace period, so this
is treated as a blocker on further public amplification (HN/Reddit/vendor
outreach) until answered.

## Hold line until counsel replies
No Show HN, no r/androiddev launch post, no vendor emails. The email draft
(`wiki/PURESHELL-EMBEDDER-EMAIL-20261213.md`) stays unsent.
