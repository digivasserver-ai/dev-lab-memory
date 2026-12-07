# The leaked value is the Mega account password — not a Wi-Fi passphrase

**Found 2026-12-07**, while checking something unrelated (whether the Office-paperclip
precedent in `BYOK-KEY-VAULT-DESIGN.md` §5c was sound). Nothing in this doc was published by
this session; the finding is about what an earlier session published to the **private** mirrors.

The value never appears in this file. It is identified by role and by `sha256` prefix, which is
enough to be reproducible and not enough to be a second copy.

---

## 1. The correction: the record named the wrong credential

Two docs, written 2026-12-06, both say the exposure is **the WPA passphrase** and that the
remediation is to **rotate the WLAN passphrase**:

- `wiki/INTELLIJ-PUBLISH-AND-ATTENTION-20261206.md` (the CORRECTION block)
- `wiki/SESSION-CAM-AND-TRANSPORT-20261206.md` (the exclusion note)

That identification is **wrong**, and the way it is wrong matters more than the fact of it.

The string sitting in published history at `wiki/SESSION-CAM-AND-TRANSPORT-20261206.md:23` is a
10-character alphanumeric value, `sha256:e71115f7621242cd…`. It is **byte-identical** to
`MEGA_PASSWORD` in `/root/.profile:5`, which is also used as `NUTSTORE_PASS` in
`/root/.config/opencode/opencode.jsonc:566`.

Line 23 reads, with the value masked:

```
10. <VALUE> Openserve
```

So it was *filed* as a Wi-Fi PSK list entry — the shape of the line made it look like a network
password — but the value it carries is the account password for the lab's **primary byte store**.
The doc was reading the label, not the predicate. `PROOT-FAKES-EVERYTHING-20261204.md` names this
exact failure class; this is a fresh instance of it, on a credential instead of a kernel fact.

**Consequence:** rotating the WLAN passphrase would not have remediated anything. The value that
needs replacing is the one on the account that holds every backup.

## 2. One value, three systems

| role | where it lives | same value? |
|---|---|---|
| Mega account password (primary byte store) | `/root/.profile:5` | — |
| Nutstore password | `opencode.jsonc:566` | **yes, reused verbatim** |
| the string recorded as the "Openserve" PSK | published blob `71baa0d62`, line 23 | **yes** |

Whether the home WLAN passphrase is genuinely this same string is **UNVERIFIED** — the line says
so, and the line is the artefact that was already wrong once about what this value is. What *is*
verified is that the three occurrences are the same string, so at minimum one exposure covers two
live systems and possibly three.

This also breaks a policy the lab relies on: `CREDENTIALS.md` treats keys as **disposable**.
A 10-character account password for the archive of record is not a disposable key, and it should
never have been on that list.

## 3. Blast radius — measured, not estimated

| location | amount | reachable by whom |
|---|---|---|
| private **GitHub** mirror history | **12 commits** reachable from the tip | anyone with repo read access |
| private **GitLab** mirror history | same 12 commits (same SHAs) | anyone with project read access |
| current tip tree / working tree | **0** | — |
| `opencode.db` (live session store) | **528** occurrences | local |
| `train.jsonl` (lab-LLM training set) | **11** lines | local, and any future corpus build |
| `corpus-both-sides/` | **13 files** | local |
| Mega tarball `corpus-both-sides.tar.gz` | **91** lines decompressed | the Mega account itself |
| Mega tarball `home-model-data.tar.gz` | **22** lines decompressed | the Mega account itself |
| **8 local clones of the 3 PUBLIC repos, every object, all refs** | **0** | — |

The public surface is clean: profile README, `digivasserver-ai.github.io`, and
`intellij-on-proot` were each scanned across **all objects on all refs**, not just `HEAD`
(`git rev-list --objects --all | git cat-file --batch | grep -aF`), 0 hits in all eight clones.

By file, the 12 commits are: `INBOX.md` ×5, `wiki/SESSION-CAM-AND-TRANSPORT-20261206.md` ×4,
`SESSION_INDEX.md` ×3, `audit.jsonl` ×2. All 12 are ancestors of the then-current tip, which was
also the mirror tip — so they are all pushed. The earliest is 2026-10-01, meaning this is not a
one-off paste: **`SESSION_INDEX.md` carried it three times a month before anyone noticed.**

## 4. How it got in: the savepoint path

The commit that carries it is literally named:

```
71baa0d62  2026-12-06 15:18:22  savepoint 20261206_151257
```

That is the mechanism, and it is not subtle: a savepoint runs `git add -A` over a working tree
that contains whatever an assistant session wrote down, and `add -A` has no opinion about what the
text means. The tree was cleaned twelve minutes later by `ea5258ebe` ("pasted credentials
stripped"), which cleans the tree and never the history — `git show 71baa0d62` still prints it.

So this is a **savepoint-path defect**, not a paste defect. The same path also built the two
tarballs and uploaded them to Mega, which is why the value is inside artefacts *stored on the
account that the value opens*. That is circular, and it is what makes rotation rather than
rewriting the right answer.

## 5. Why the gate did not stop it — and a second, worse defect

`secret_scan()` exists in both sync scripts and runs before every commit. It is **shape-based**:

```
glpat-…  ghp_…  github_pat_…  hf_…  f_…  (MEGA_PASSWORD|NUTSTORE_PASS|…)=<value>
```

A bare 10-character alphanumeric string has **no shape**. It is indistinguishable from a word, a
hostname fragment, or a base32 chunk. No amount of pattern-writing fixes that, which is the honest
limit of shape scanning and the reason the fix has to be value-based.

The second defect is worse, and it was introduced *by the remediation*: to catch this one value,
the literal itself was added to that pattern (`/root/github_sync.sh:145` and the identical scan in
`gitlab_sync.sh`). Three problems, in ascending order of seriousness:

1. **the gate script now contains the secret it exists to protect** — a gate file is a file, and
   it is on a disk that the lab has watched leak twice;
2. it protects **exactly one value**; the next secret, and the same secret after rotation, are
   invisible to it;
3. a pattern that must be hand-edited after each leak is a **checklist, not a control** — it
   encodes the last incident instead of the class of incidents.

## 6. The fix: test values, not shapes

`/root/bin/secret_gate.py` (new) loads the **live** values out of the stores that own them —
`/root/.profile`, `opencode.jsonc`, `/root/.secrets/*` — and looks for those exact strings in the
bytes about to leave.

Design points that are deliberate, not incidental:

- **values are never printed, logged, or written.** A finding is
  `NAME  path:line  sha256:…`, enough to reproduce and not enough to re-leak.
- **nothing goes through argv**, so no value reaches `/proc/<pid>/cmdline` (world-readable here).
- **rc=2 when it loads no secrets.** An empty secret list makes every scan vacuously clean — that
  is F-012 wearing a security hat, and it refuses rather than report a pass it did not earn.
- **modes**: `--staged` (the lines a commit will add), `--tree`, `--rev`, `--tar`, `--list`.
- rotation needs **no code change**: change the value in `.profile` and the gate follows.

`--staged` scans only *added* lines on purpose: unchanged lines are already in history, so
re-reporting them would make every commit after the first fail forever.

## 7. What only the owner can do

The gate prevents the next one. It cannot revoke this one. Ordered, and the order matters:

1. **Change the Mega account password.** This is the remediation; everything else is mitigation.
   It also makes the copy in history inert.
2. **Establish whether the WLAN PSK is really this same string** — the lab's own record says it is,
   and that record has already misidentified it once. Check, do not assume, before deciding
   whether the Wi-Fi password also needs changing.
3. **De-duplicate `NUTSTORE_PASS`.** Nutstore has been parked on a 401 for weeks; giving it its own
   random value costs nothing and removes a second system from the blast radius.
4. **Re-run `secret_gate.py --list` afterwards** and confirm the old value no longer appears —
   a rotation is not done until the old value is gone from the stores, not merely replaced in one.

**Why not a force-push:** both repos are `private` (verified via API), the hard rules forbid
rewriting published history, and a rewrite would not help anyway — the value is also in
`opencode.db` 528 times and inside two Mega tarballs. Rotation is the only remedy that reaches all
four locations at once.

## 8. Evidence tags

- **VERIFIED** (2026-12-07, live): the 12 commits reachable from the tip that carry the value, and
  their per-file counts · `git show 71baa0d62:wiki/SESSION-CAM-AND-TRANSPORT-20261206.md` line 23
  is the only occurrence in that blob, and the token there is byte-identical to `MEGA_PASSWORD`
  (`sha256:e71115f7621242cd…`, length 10) · the same value is `NUTSTORE_PASS` at
  `opencode.jsonc:566` · absent from `HEAD` and from the working tree · 528 occurrences in
  `opencode.db` · 11 lines in `train.jsonl`, 0 in `raw/clean/a/b` · 13 files in `corpus-both-sides`
  · 91 and 22 decompressed lines in the two Mega tarballs · **0 hits across 8 clones of the 3
  public repos, all objects, all refs** · the literal is present in the shape pattern at
  `github_sync.sh:145`.
- **CORRECTED**: the identification in `INTELLIJ-PUBLISH-AND-ATTENTION-20261206.md` and
  `SESSION-CAM-AND-TRANSPORT-20261206.md` — the exposed value is the **Mega account password**,
  not the WPA passphrase. The *exposure* finding in those docs was right; the *name* was wrong,
  and a wrong name points remediation at the wrong credential.
- **UNVERIFIED**: whether the home WLAN passphrase is genuinely the same string (the record says
  so; the record is the thing that was wrong) · whether the Mega tarballs are still retrievable
  (the uploads were never read back — `MEGA-BACKUP-ATTEMPT-20261205.md` records that as
  INCONCLUSIVE) · whether any *other* live secret is also in history — `leak_scan.sh` is the
  instrument for that and was not completed this session.
- **NOT CLAIMED**: that the public surface was ever exposed. Eight clones, every object, 0 hits.
  The audience is whoever holds repo access or the Mega account.
