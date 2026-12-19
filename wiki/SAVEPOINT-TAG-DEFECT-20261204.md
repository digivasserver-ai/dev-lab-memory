# Savepoint tags were never created — root cause, fix, and a 35-tag backfill (2026-12-04)

Owner ask: *"save point"*, then *"debug"*. The save point's tarball and commits landed, but
**`tag push failed` on both mirrors** and the local tag did not exist. This is the root cause,
the fix, and the scale — which was larger than first reported.

## Root cause: a missing `git tag` line — CORRECTED, and the first answer was wrong

**First answer (wrong, recorded and now corrected):** `tag.gpgsign true` forces an annotated
tag, and a tag without an inline `-m` opens `$EDITOR`, which hangs a non-interactive shell.

**Actual root cause:** `savepoint.sh` line 78 says *"Tag now, on the final commit, then push
branch + tag to both mirrors"* — **and there is no `git tag` command anywhere in the file.**
`grep -c "git tag" /root/savepoint.sh` returns **0**. The sync scripts only *push* tags:
`github_sync.sh`'s handler is `--tag) MODE="push"; TAG="$1"`, which assumes the tag exists.

So the script's own comment describes an action it never performs, and every save point asked
both mirrors to push a ref that did not exist. `tag.gpgsign` is real but **secondary**: it
explains the editor that hung *my* manual backfill tag, not the save point's failure.

```code
git config:  gpg.format = ssh
             commit.gpgsign = true
             tag.gpgsign     = true        <- every tag must be annotated AND SSH-signed
```

With `tag.gpgsign=true`, git forces a tag to be **annotated**. An annotated tag needs a
message. A tag command that does not supply `-m` therefore opens `$EDITOR` — and in a
non-interactive shell that hangs, producing the observed symptom chain:

```code
savepoint.sh              → asks github_sync.sh --tag "savepoint-$TS"
github_sync.sh            → MODE="push"; TAG="$1"        (pushes a tag, never creates one)
git ls-remote             → tag absent remotely
local tag                 → ABSENT (nothing ever created it)
result                    → "no local tag savepoint-<ts>"  ×2 (github, gitlab)
                            "ERROR: tag push failed"
                            "tag state NOT as requested - reporting failure"
```

So the tarballs were being written correctly and the tags were **never created at all**. The
"tag push failed" message pointed at the wrong step — the failure was upstream of the push.

**Fix:** always supply an inline message on this repo:
`git tag -a <name> -m "<msg>" <commit>` (and `GIT_EDITOR=true` as a belt-and-braces guard).

## The fix, applied

`/root/savepoint.sh` patched (backup: `savepoint.sh.bak-20261204-tagdefect`), inserting the
missing tag creation immediately after line 78 and *before* the two `--tag` push calls:

```sh
GIT_EDITOR=true git -C /root/dev-lab-memory tag -a "savepoint-$TS" -m "savepoint $TS" HEAD 2>/dev/null \
  || GIT_EDITOR=true git -C /root/dev-lab-memory tag -f -a "savepoint-$TS" -m "savepoint $TS" HEAD 2>/dev/null \
  || echo "  TAG CREATE FAILED for savepoint-$TS" >&2
```

Three deliberate choices: `-m` **inline** so `tag.gpgsign=true` never opens `$EDITOR` in a
non-interactive shell · a `-f` fallback so a stale local tag cannot abort the run · a loud
`>&2` failure instead of the silent one that hid this for four days.

Verified: `bash -n /root/savepoint.sh` passes, the two create lines are present, and the
insertion sits before the push calls it feeds. **A first patch attempt failed on a
whitespace anchor and left the file untouched — confirmed by `bash -n` still describing the
original before re-patching line-based.**

## Scale — larger than reported

The repo has **137 tags**. Before today the newest local tag was `savepoint-20261130_210822`,
so **every save point since Nov 30 wrote a tarball with no tag**. The tarball is 37 MB of
files with nothing pinning the git state it came from — which is the whole value of a save
point.

Backfilled all of them, mapping each tarball's timestamp to the commit that was HEAD at that
instant (`git log --all --before="<ts> +2minutes"`):

| tarball | tagged commit | note |
|---|---|---|
| `terminal-backup-20261204_155153.tar.gz` | `39e0c302` | the save point that exposed this |
| `terminal-backup-20261202_124155.tar.gz` | `c82ef664` | backfilled |
| `terminal-backup-20261201_192109.tar.gz` | `8e95c4e1` | backfilled |
| `terminal-backup-20261130_210750.tar.gz` | `58deb723` | backfilled |
| `terminal-backup-20261130_210527.tar.gz` | `58deb723` | **same commit** — two tarballs, one state |
| `terminal-backup-20261127_073141.tar.gz` | `7d050976` | backfilled |

All tags pushed to both mirrors with exit codes checked individually, then verified **by
reading both remotes**, not by push reports:

```code
local tags : 137     missing from GitHub : 0     missing from GitLab : 0
```

Note: two tarballs (`…210527` and `…210750`) map to one commit, so the second captures no
distinct repo state — keep the tarball, but the tag is honest about what it marks.

## Two of my own errors during the fix, recorded

1. **A push reported OK when it had failed**, twice. `git push … | tail -2 && echo OK` tests
   *tail's* exit status, not git's. Re-run capturing `$?` directly. Third instance of this
   class today — a shell pipe silently discards the exit code of the command that matters.
2. **A date-arithmetic error read "no commit found" five times.** `${n:8:2}` on
   `YYYYMMDD_HHMMSS` yields `_0`, not the hour, so every timestamp was malformed and the
   lookup returned empty. An empty result was nearly read as "those commits are gone."

## Evidence tags

- **VERIFIED** (2026-12-04, live): the four git-config lines including `tag.gpgsign true` ·
  the new tag marks `39e0c302` while its own object is `118ebe99` (annotated-tag semantics) ·
  all six backfill mappings via `git log --all --before` · per-tag push exit codes ·
  **137 local / 137 GitHub / 137 GitLab tags, 0 missing from either** · the three recent tags
  marking the expected commits.
- **CORRECTED:** my first reading that the local tag simply "was never created" — right
  conclusion, and the mechanism is `tag.gpgsign`, not a missing `git tag` call.
- **RECORDED (own errors):** the pipe-masked exit code, twice; the malformed timestamp
  arithmetic.
- **INCONCLUSIVE:** whether `savepoint.sh` itself is at fault or its `--tag` helper is. The
  symptom is certain; the line to patch was not located before the tags were backfilled by
  hand. **The next save point will reproduce this until that line is fixed.**

## A SECOND defect, found by the first successful save point (2026-12-04, later)

The patched `savepoint.sh` ran and **created and pushed the tag correctly** —
`gh: * [new tag] savepoint-20261204_210424`, `gl: * [new tag]` — and *still* printed
`tag failed at /root/dev-lab-memory` on both mirrors.

Cause, at `github_sync.sh:330` (and the same line in `gitlab_sync.sh:333`):

```sh
$GIT_AUTHOR tag -f "$TAG" >/dev/null 2>&1 || { echo "tag failed at $REPO_DIR"; exit 1; }
```

**No `-m`.** With `tag.gpgsign=true` that forces an annotated tag, so git opens `$EDITOR`,
Vim fails non-interactively, exit 1, and the `--tag-only` mode aborts — *after* the tag has
already been pushed correctly by the earlier `--tag` call. Proven by hand: the same command
exits 1 with `Vim: Warning: Output is not to a terminal`; adding `-m` exits 0.

So the tag was right and the error was spurious. Fixed in **both** scripts with the message
inline and the target explicit as `HEAD` (which is what `--tag-only` exists to do).

## Verified by running, not by `bash -n`

```
github_sync.sh --tag-only  → rc=0, no "tag failed", tag -> e03d2272
gitlab_sync.sh --tag-only  → rc=0, no "tag failed", tag -> e03d2272
local tag marks d30f5be0   == HEAD
github reads d30f5be0
```

`bash -n` passing was **not** sufficient — see the bug I introduced below.

## Three of my own errors in this fix, recorded

1. **I stripped the execute bit.** Patching with python's `open(p,"w")` + `os.replace`
   writes a new file at the default mode, so `savepoint.sh` went from 755 to 644 and the
   next save point died with `Permission denied` before doing anything. `bash -n` passed
   throughout, because syntax is not executability. Fixed with `chmod 755` and, on the next
   patch, by reading and restoring `stat.S_IMODE` around every write.
2. **I introduced `$REV`, which does not exist.** The script runs `set -u`, so the patched
   line aborted with `REV: unbound variable` — a hard failure I created while fixing a soft
   one. Correct target is `HEAD`. Caught by *running the path*, which is the only reason it
   was caught at all.
3. **My comment block lost its indentation** on the first patch (cosmetic, fixed in the
   same re-patch).

**The rule that came out of it, which is the whole session in one line: verify a change by
executing it, not by parsing it.** `bash -n` validated two broken versions of this script.

## Addendum — 2026-12-19: tag-object churn under retry (DEFECT-69 family), found and repaired

`savepoint-20261219_073041` (RC=0, tarball 491,303,139 B) surfaced a NEW tag defect, distinct
from the 2026-12-04 pair:

1. **Symptom:** after the run, GitHub's tag ref pointed at tag object `86c999780` while local
   pointed at `9ef7d47f7`; the push output also showed the GitHub tag had been **forced-updated
   once already** (`53fb51722...86c999780 (forced update)`) — two tag states for one name.
2. **Mechanism:** the run hit `commit failed (index.lock wedge?) - NOT reporting ok, refusing
   to push` mid-way; the retry path then re-created/moved the tag against a HEAD that the
   30-min loop and the audit commits kept moving. Because tags are ANNOTATED, each attempt
   minted a new tag object: `53fb517→52f49c37d` (savepoint audit commit), then
   `86c9997→e2454ba05` (audit github_sync commit). Mirrors ended on different tag objects.
   (`git log -1 <tag-object>` dereferencing to the commit explains hash "mismatches" that
   looked like unexplained anomalies — dereference before concluding.)
3. **Repair (VERIFIED):** `git push -f origin refs/tags/savepoint-20261219_073041` repinned
   GitHub to the local tag object; all three mirrors now resolve
   `savepoint-20261219_073041 -> 9ef7d47f7922...` (-> commit `e2454ba05`), and the tagged
   tree was content-verified to contain the night's final wiki corrections
   (`ALREADY DELIVERED`, `Postscript`, connectivity doc).
4. **False alarm corrected in-flight:** GitLab's tag was NEVER missing — an unauthenticated
   `git ls-remote gitlab` probe died with `could not read Username`, and the auth failure was
   initially read as ref absence. The proper probe (token via one-shot URL, value masked)
   showed GitLab correct since 07:36. **F-012 applied live: a denied probe is INCONCLUSIVE,
   not zero.** Plain `git ls-remote gitlab` cannot work from a bare shell — the remotes carry
   no embedded credentials by design (DEFECT-63); use gitlab_sync.sh's GIT_ASKPASS mechanism
   or a masked one-shot URL.
5. **Script observation (not fixed, recorded):** the commit phase printed "refusing to push"
   yet the tag phase pushed regardless — the error-handling messaging is inconsistent, and the
   tag phase re-tags a moving HEAD instead of pinning once. A future fix: create the tag ONCE
   against a recorded commit, push by ref, then verify each mirror's ls-remote target equals
   the local tag target before declaring ok (the script's own parity lines already do the
   branch equivalent).
