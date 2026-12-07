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
10-character alphanumeric value, `sha256:2e9bee560f70…`. It is **byte-identical** to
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
`gitlab_sync.sh`). **That literal has since been removed structurally** — located by its position
between two anchors, deleted without ever being written into a patch file, argv or log — and the
value test in `secret_scan()` is now delegated to `secret_gate.py --rev` / `--tree` in both scripts,
which stay byte-identical after comment-stripping. Three problems, in ascending order of
seriousness:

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
  (`sha256:2e9bee560f70…`, length 10) · the same value is `NUTSTORE_PASS` at
  `opencode.jsonc:566` · absent from `HEAD` and from the working tree · 528 occurrences in
  `opencode.db` · 11 lines in `train.jsonl`, 0 in `raw/clean/a/b` · 13 files in `corpus-both-sides`
  · 91 and 22 decompressed lines in the two Mega tarballs · **0 hits across 8 clones of the 3
  public repos, all objects, all refs** · the literal was present in the shape pattern at
  `github_sync.sh:145` and has since been **removed** — both scripts parse, both hold zero live
  values, and their `secret_scan()` bodies are identical after comment-stripping
  · **three live credentials in the published TREE** (40 findings / 40 distinct files), redacted and
  published clean; verified by `git show origin/master:<path>` showing `<REDACTED:…>` and zero live
  values, and by the gate reading `--rev origin/master` = 0, `--rev HEAD` = 0, `--tree .` = 0
  · **both mirrors, one command, same commit**: `gh api …/branches/master` =
  `glab api …/branches/master` = local HEAD at the time of writing. The SHA is deliberately not
  pinned here — this repo takes a commit every 30 minutes, so a SHA in prose is a timestamped
  sample; the durable check is the three gate reads above, which must all print 0
  · the hook is proven by execution in a throwaway repo with three live values at once —
  staged → redacted in the committed blob; modified-not-staged → redacted in the committed blob;
  untracked → redacted on disk but absent from the commit; and a document that merely MENTIONS
  a marker is **not** swept into the commit.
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

## 9. Second finding, same day: three live credentials were in the published TREE

Section 3 measured history. Measured against the **current tree**, the gate found three live
credentials that were still being published on every push:

| secret | files | fingerprint |
|---|---|---|
| `BREV_API_KEY` | 38 | `sha256:b85742c22d20` |
| `HC_API_KEY` | 1 (`API_KEYS_INDEX.md`) | `sha256:db2b9750f913` |
| `LANGSMITH_API_KEY` | 1 (`wiki/TYPESAFE-AI.md`) | `sha256:eac36a1f13f7` |

40 findings across 40 distinct files, one occurrence each, and **each hit byte-identical to a live
store value** — that identity is what makes the finding proof rather than a shape guess. The two
single-file cases sat on `export` lines and in the API index, i.e. exactly where a reader would
look for them.

They were redacted in two commits — `6ac1beeea` (3 files) and `65b86c385` (31 files) — and **both
were undone**. That is the part worth keeping.

## 10. Why redaction-at-a-point-in-time failed, and the commit-time fix

Measured, not inferred:

- `65b86c385` landed at **01:22:14**. **2205 files under `sessions/` carry that same mtime**, so a
  bulk writer rewrote the tree at the second the clean commit landed. The writer is still
  **UNVERIFIED**: no `reset`/`checkout`/`restore`/`read-tree` exists in any lab script (only
  vendored third-party code), there are no installed git hooks at that time, and `core.hooksPath`
  is default.
- Three minutes later the mapper's own 30-minute pass ran `git add -A && git commit` and published
  it again: **`61e49176e` "auto scan 20261207_012520" carried 38 findings**.

So the lesson is structural: any publish path that commits *whatever is in the worktree* converts
every later restore into a re-publication. Redacting once cannot hold.

**The fix is `.git/hooks/pre-commit`** (tracked copy `tools/git-hooks/pre-commit`), so the property
belongs to *committing* instead of *an event*, and every caller passes through it — the mapper's
auto-scan, savepoint, the ai-memory hourly commit, a manual commit.

**Three** staging strategies failed before the working one, every one caught by **executing** the
hook rather than reading it:

1. parse the redactor's stdout — on the real repo that output came back **empty** while the files
   were in fact rewritten, so the commit silently contained only the hook file;
2. stage the before/after `git diff` delta — missed a tracked file that was modified with a value
   but not staged;
3. stage any modified file carrying a `<REDACTED:` marker — swept an edited doc that merely
   *mentions* a marker into an unrelated commit, i.e. it widened a deliberate partial commit.

The working rule: **stage exactly the tracked files the scanner reported as holding a live value**,
taken *before* redaction. That is precisely the set that needs fixing and nothing else. Two further
defects of the same kind surfaced while proving it:

- `exit 1` inside `... | while read -r p` exits only the **subshell**. The hook printed "refusing"
  and then returned 0, so the commit went through — a guard that cannot fail is not a guard.
- `--tree <absolute path>` prints **absolute** paths, so `git ls-files --error-unmatch` rejected
  every entry and the staging loop did nothing while the redaction had already happened on disk.
  The scan now runs from the repo root and normalises both `./` and the absolute prefix.

It also retries the index lock, because the 30-minute mapper holds it, and **refuses** rather than
passing if a stage cannot be made: a silent pass here is exactly how a leak gets published.

Proven in a throwaway repo, four cases at once: staged+leaky → committed redacted, live `NONE`;
modified+leaky → committed redacted, live `NONE`; untracked+leaky → redacted on disk but **absent**
from the commit; a document that merely mentions a marker → **not** swept in, its edit stays
uncommitted; an unrelated clean change → committed normally.

Also fixed in the same pass: `secret_scan()` printed `printf '%s\n' "$hits"`, i.e. **the matched
line text** — so a firing gate wrote the secret it had just caught into `/tmp/map_storage.log`.
It now prints `path:line` only.

**My own rules breach, recorded rather than hidden:** two commands this session extracted the
10-character value with `sed -E 's/…/…/'` and `grep -oE '<value>'`, putting it in **argv**, which
is world-readable at `/proc/<pid>/cmdline` here. No new surface was created — that store already
held 528 copies — but the method was wrong; the gate extracts by reading files in-process, and so
should every probe.

## 11. The archive is the artifact that actually leaves the device

Every gate above covers what is *committed*. The tarball was never inspected, and it is the one
thing that both leaves the device and lands on the account the password opens.

`secret_gate.py --tar` on `/sdcard/Download/terminal-backup-20261206_151257.tar.gz` (39 778 322 B)
found **two distinct leak paths in one archive**:

| path inside the archive | secret | why it is there |
|---|---|---|
| `backup/opencode.jsonc`, `opencode.jsonc.bak-221237`, `.bak-222223` | `MEGA_PASSWORD` | `/root/backup` was in the tar list |
| `github_sync.sh:145`, `gitlab_sync.sh:138` | `MEGA_PASSWORD` | the sync scripts, pre-fix, carried the literal |
| `dev-lab-memory/sessions/terminal_*.md` | `BREV_API_KEY` | the pre-redaction worktree copy |

`/root/backup` turned out to be a **20-file snapshot from 2026-09-30/10-01** — the lab's first day —
and nothing reads it: the memory repo carries the real state and
`/root/.config/opencode/opencode.jsonc` is the live config. So it cost a restore nothing and put a
plaintext copy of the account password into every savepoint archive for two months.

**Fix, measured in this order:** drop `backup` from the tar list in `savepoint.sh`, then build the
**same archive** with the updated list to `/tmp` and gate it — `27 684 648 B`, **0 findings,
rc=0**. Only then was a hard gate wired in, because a gate that refuses every legitimate backup is
not a gate. It now runs `--tar` after the verified build, refuses to let the savepoint report `ok`
when the archive carries a value (`result:"tarball_leak"` in the audit line, non-zero exit, an
explicit *do NOT upload*), and fails closed if the gate is missing. Exercised in all three
branches: clean archive → `ok`; archive holding one live value → `tarball_leak` naming
`BREV_API_KEY` and `sha256:b85742c22d20`; gate absent → `tarball_leak`.

**What this does NOT fix, stated plainly:** the archive still contains `dev-lab-memory/.git`, so
anyone holding a tarball can recover the value from history with `git log -p`. Git objects are
zlib-compressed, which is why a byte scan does not flag them — that is a limit of the scan, not
evidence of absence. Dropping `.git` would make the backup unrestorable, and rewriting published
history is barred. **The tarball remains a carrier of this value until the password is rotated**;
what changed is that no *new* plaintext copy can ride out and the old `backup/` copies stop
multiplying.

Two further facts worth keeping: the tarball is a **credential store by design** (it carries
`~/.profile` and the config so a restore can reconnect), so its presence on Mega is not a bug to
fix but a risk to size; and it is uploaded to the account it authenticates, which is the circularity
that makes rotation the only real remedy.

## 12. The training set and the corpus carried it too — and the source DB still does

An earlier probe reported "11 hit-lines in `train.jsonl`". That was a **single-value** scan and it
understated the problem by an order of magnitude. The gate's full value set measured:

| artefact | findings | distinct secret names |
|---|---|---|
| `/root/home-model/data` (6 JSONL) | **64** | 18 |
| `/root/corpus-both-sides` (15 832 files) | **201** lines / **219** occurrences | 19 |

Both are derived from `opencode.db`, which is where the values actually live. A training set is a
publication: a model trained on a working credential learns to emit one.

**Scrubbed, then verified by two independent methods.** `--redact` on the corpus took 32 s and
rewrote 48 (file, secret) pairs across 33 distinct files. A separate in-process walk then counted
**219 `<REDACTED:` markers in 219 occurrences**, matching the redactor's own 219 — and the JSONL was
re-parsed afterwards: **15 039 lines, 0 malformed**, so redaction did not corrupt the data.
`--tree` on both trees now returns 0.

**Then the durable half: the builders scrub themselves.** `corpus_both_sides.py` and
`train_dataset.py` each gained a `scrub_and_verify(outdir)` that runs at the end of `main()` and
**raises** rather than warns — an unscrubbed dataset that prints a warning still gets uploaded.
Proven both ways: on a seeded temp directory it redacted and returned 0; with the gate pointed at a
nonexistent path it raised `FATAL`. Modes preserved (755), both parse.

**Proven end-to-end against the poisoned source, which is the only test that counts:** the real
builder was re-run against the 949 MB `opencode.db` — the database that still holds 528 copies —
and produced 15 839 sessions, redacting **50 file/secret pairs** in its own output; the independent
walk then found **0** live values and 355 markers. A rebuild can no longer reintroduce them.

**One dynamic worth naming.** After the rebuild the marker count rose from 219 to 355 while markers
stayed concentrated (one session carries 124, another 67) and five of the most recent sessions carry
4-6 each. The most consistent explanation is **self-reinforcement**: reading a poisoned session into
a new conversation re-inserts the value into `opencode.db` under a new session id, which multiplies
the copies in the source each time a session doc is read. **INFERRED, not proven** — what is proven
is that the source DB is refilled from the sessions and the corpus is refilled from the source.

**Bundles rebuilt.** The two tarballs already uploaded to Mega carried the same values (195 and 64
findings). They were rebuilt from the scrubbed sources and re-verified:

| bundle | tainted `sha256` | clean `sha256` | findings |
|---|---|---|---|
| `corpus-both-sides.tar.gz` | `cd775bf6a38e35aa…` | `f8bb64a5181f3d51…` | 195 → 0 |
| `home-model-data.tar.gz` | `6fbfce459bf7521a…` | `dec730e42d37ddea…` | 64 → 0 |
| `metrics.tar.gz` | `117cb896d90cf5b9…` | unchanged | 0 → 0 |

The tainted hashes stay in this record on purpose: an upload that *cannot* be re-read is only
identifiable by the hash of what was sent, and `MEGA-BACKUP-ATTEMPT-20261205.md` already recorded
that the earlier uploads were never read back. **Re-uploading is therefore INCONCLUSIVE until it is
read back**, and the 528 copies inside `opencode.db` are a standing exposure for every future corpus
build: the scrub makes each build clean, it does not clean the source.

## 13. The Mega half, closed by readback — and three mega.py defects found doing it

§12 left this deliberately open: the clean bundles had been *built* and verified locally, but the
earlier uploads had never been read back, and `MEGA-BACKUP-ATTEMPT-20261205.md` had already recorded
that three uploads "reported success" with no read confirming any of them. **An upload's own return
value is not evidence.** That is now closed the only way it can be: the stored bytes were downloaded
and hashed.

| object | id | bytes | readback `sha256` | verdict |
|---|---|---|---|---|
| `corpus-both-sides.tar.gz` | `Tm4TGYzS` | 31 421 568 | `f8bb64a5181f3d51…` | **VERIFIED** — matches the local file |
| `home-model-data.tar.gz` | `urIh0L4Q` | 8 535 089 | `dec730e42d37ddea…` | **VERIFIED** — matches the local file |
| `metrics.tar.gz` | `zuphCLaK` | 17 889 | — | never tainted, left alone |

The two tainted objects are gone from the folder, confirmed by a listing in a fresh process:
`auxTTJzS` (29 467 701 B) and `7ix2DCqT` (8 373 839 B) — the exact pre-scrub sizes recorded in §12.

**Getting there exposed three defects in `mega.py`, each found by running it, not by reading it.**

1. **`download()`'s second argument is a DIRECTORY, not a filename.** Passing a full path produced
   `/tmp/.mega-verify-<name>/<name>` and the readback died `[Errno 2] No such file or directory`.
   That is a defect in the *readback*, and it reports as "the upload failed" — the same false
   negative that made 41l's uploads look unverifiable. Fixed by downloading into a real temp dir and
   taking whatever single file lands in it.
2. **`rename()` wants the `(handle, dict)` pair, not the handle.** It begins `file = file[1]`, so a
   string id raises `string indices must be integers` — **after** a verified readback, which parks a
   correct object under `.upload-<name>.tmp` while the old copy keeps answering to the real name.
   Fixed by passing the pair, and a `promote` subcommand was added to finish exactly that state.
3. **`get_files()` is cached per session, so a second `walk()` after a mutation is stale.** Deleting
   `auxTTJzS` and then re-listing in the same process still showed it alive, and the same read
   reported three nodes named `corpus-both-sides.tar.gz` when a fresh process saw one. **This is the
   mechanism behind 41l's "0, then 24, then 3" listing counts** — a listing is a memory of a
   moment, not a liveness signal (the same lesson as `pgrep` and the stale ARP entry).

**Also worth recording: `upload()` returned `None` for every file, and every upload worked.** The
node had to be found by name afterwards. So in this version an upload's return value is not merely
weak evidence, it is empty — the object's existence and its hash are the only evidence there is.

Durable rules that came out of this, in order of how much time they cost:

- **One mutation per process; verify in a fresh process.** Any check that shares a session with the
  thing it checks is not independent evidence. (The same rule already cost this lab the `gh api` 401
  after a token rotation, and the §10 hook's first staging attempt.)
- **`set -a; . /root/.profile` breaks the shell.** It exports values large enough that argv+envp
  exceed `ARG_MAX`, so every later `fork` fails `Argument too long` (rc=126) — the first attempt to
  list a Mega folder died there, not at the network. `/root/bin/mega_run.py` reads only the two
  names it needs, in-process, and executes the child with a size-filtered environment.
- **Never put a secret in argv.** `/proc/<pid>/cmdline` is world-readable in this proot, so the
  values travel by envp only.

**What this does and does not fix.** The three objects that leave the device for Mega are now proven
clean and proven stored. It does **not** clean `opencode.db`, which still holds the 528 copies that
every corpus build reads from — the scrub makes each *build* clean, it does not clean the *source*.
Rotation remains the only remedy that reaches it, and that is an owner action.

## 14. This record's own fingerprint was unreproducible — corrected

While reconciling `leak_scan.sh` against the gate, the two tools printed **different** fingerprints
for the same secret:

| tool | `MEGA_PASSWORD` |
|---|---|
| `leak_scan.sh` | `sha256:2e9bee560f70` |
| this document (§1, §10) | `sha256:e71115f7621242cd…` |

Both tools compute `hashlib.sha256(value.encode()).hexdigest()[:12]`, so identical algorithm and
identical truncation. That means one of the two byte strings was wrong. Run in-process, both loaders
(`leak_scan.sh`'s regex and `secret_gate.py`'s own `load_secrets()`) return **the same 10-character
value** → `sha256:2e9bee560f70`. The document was the odd one out.

**The cause, measured rather than guessed:** `e71115f7621242cd` is exactly
`sha256(value + "\n")[:16]`. Two defects hide in that one number — a **newline in the hash
preimage**, and **16 hex characters where the tools print 12**. Neither tool can produce it, so no
reader could ever have matched this record's fingerprint against `--list` or `leak_scan.sh` output.

**What this does and does not invalidate.** The counts in §1-§13 were produced with `git grep -F` and
direct byte comparison on the **value**, not on the fingerprint, so the newline never entered them —
the blast radius, the 12 commits, the 528 `opencode.db` copies and the 0-hits public sweep all
stand. What was wrong was the **published identifier** for the secret this entire record is about.
Both sites are corrected in place. The other three fingerprints this record cites —
`b85742c22d20` (BREV), `db2b9750f913` (HC), `eac36a1f13f7` (LANGSMITH) — were re-read against
`secret_gate.py --list` and match exactly.

**The rule this came from and re-teaches: a fingerprint is a derived value, and a derived value has
to be reproducible by the tool of record.** Publish it from the tool's own output — never retype it,
never recompute it by hand, and never hash a line when the tool hashes a value. A number that two
tools disagree about is not a minor inconsistency; it is the identity of the thing being tracked, and
a wrong one silently breaks every cross-reference that depends on it.

## 15. leak_scan.sh rewrite and the full sweep (2026-12-07)

The original `/root/leak_scan.sh` slurped every target into RAM: `opencode.db` is 1.04 GiB,
the `/sdcard/Download` terminal-backup tarballs decompress to ~1.5 GiB total, and the git
object store was read whole — on a device with 208 MB MemFree. It was killed twice (the OOM
killer takes the biggest process, `opencode serve`). It was rewritten (2026-12-07) to stream:
every source is read in 4 MiB chunks with a 92 B overlap window, so a secret that straddles
a chunk edge is counted once (`count = buf.count(v) - tail.count(v)`). Verified on a fixture:
a secret at offset 505 with `LEAK_SCAN_CHUNK=512` counted once, a clean repo CLEAN, and a
fake `ghp_` shape was caught by the shape sweep. The rewritten scan also takes its secret
set from `secret_gate.py` (the commit gate's enforced set, 27 secrets) instead of the raw
`.profile` regex (19), and reports values the gate does not enforce, with the reason:
`SERVICE_KEY` (name not in KEY_HINT; a documented placeholder in `API_KEYS_INDEX.md`) and
`CLOUDFLARE_R2_ACCESS_KEY_ID` (a key ID, not a secret). Both are identifiers/placeholders,
not credentials.

Full run (2026-12-07 ~16:00Z, ~12 min; the git store + working tree pass peaked at ~174 MB
RSS, the opencode.db read alone is 1.04 GiB and is streamed in chunks).

Result: **20/27** enforced secrets have copies somewhere; 7 are CLEAN.

Clean (7): `GITHUB_TOKEN`; `gdrive_client.json.bak-20261119-155555:client_secret`;
`gdrive_client.json.bak-20261119-165204:client_secret`;
`gdrive_client.json.bak-20261119-170619:client_secret`;
`cloud_platform_token.json:access_token`; `cloud_platform_token.json:refresh_token`;
`client_secret_19567723801-...:client_secret`.

Of the 20 with copies, the four already recorded in the git object store (present
in the object store per the leak scan's object-store pass; for `MEGA_PASSWORD` this
is established by §1 as published history; the redaction removed them from the
current tree only — `secret_gate --rev HEAD`
scans the tree at the ref, not the history, so it cannot see this):

- `BREV_API_KEY`: git:all-objects 168; .bash_history 2; opencode.db 31;
  13 terminal-backup tarballs (37-38 each); opencode.db:session_message 32;
  sessions/terminal_785..terminal_814 (1-2 each).
- `HC_API_KEY`: git:all-objects 2; 13 terminal-backup tarballs (1 each).
- `LANGSMITH_API_KEY`: git:all-objects 1; 13 terminal-backup tarballs (1 each).
- `MEGA_PASSWORD`: git:all-objects 8; 13 terminal-backup tarballs (5-6 each);
  backup/opencode.jsonc, backup/opencode.jsonc.bak-221237, backup/opencode.jsonc.bak-222223 (1 each).

The other 16 (GITLAB_TOKEN, GMAIL_APP_PASSWORD, OPENROUTER_API_KEY, HF_TOKEN,
NVIDIA_API_KEY, CLOUDFLARE_API_TOKEN, CLOUDFLARE_R2_SECRET_ACCESS_KEY, CLOUDFLARE_API_TOKEN_2,
RENDER_API_KEY, RENDER_API_TOKEN_2, OPENCODE_API_KEY, ENDPOINT_TOKEN, apiKey,
gdrive_client.json:client_secret, gdrive_client.json.bak-20261017-internal:client_secret,
gmail_client_secret.json:client_secret) have copies only in the opencode.db locations
(.local/share/opencode/opencode.db plus the opencode.db row locations).

Caveat: the opencode.db-derived counts count the same data twice (the file scan and the
sqlite row join both read the same database); the deduplicated copy count is smaller.

Shape sweep (secret shapes never seen in `.profile`): `github-pat` (git:all-objects 1350;
opencode.db 289; opencode.db:session_message 275; terminal-backup tarballs 8 each),
`gitlab-pat` (opencode.db 239; opencode.db:session_message 169; opencode.db:part 68;
terminal-backup tarballs 2 each), `assign-secret` (opencode.db 92; opencode.db:session_message
83; git:all-objects 4; terminal-backup tarballs 2 each), `private-key` (opencode.db 3;
opencode.db:session_message 3).
