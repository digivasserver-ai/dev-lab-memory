# Savepoint tags were never created — root cause, fix, and a 35-tag backfill (2026-12-04)

Owner ask: *"save point"*, then *"debug"*. The save point's tarball and commits landed, but
**`tag push failed` on both mirrors** and the local tag did not exist. This is the root cause,
the fix, and the scale — which was larger than first reported.

## Root cause: `tag.gpgsign true` with no inline message

```code
git config:  gpg.format = ssh
             commit.gpgsign = true
             tag.gpgsign     = true        <- every tag must be annotated AND SSH-signed
```

With `tag.gpgsign=true`, git forces a tag to be **annotated**. An annotated tag needs a
message. A tag command that does not supply `-m` therefore opens `$EDITOR` — and in a
non-interactive shell that hangs, producing the observed symptom chain:

```code
git tag <name>            → editor opens (no message supplied)
non-interactive shell    → hangs, or dies when the editor fails
result                    → "no local tag savepoint-<ts>"
savepoint.sh              → "ERROR: tag push failed"  ×2 (github, gitlab)
                            "tag state NOT as requested - reporting failure"
```

So the tarballs were being written correctly and the tags were **never created at all**. The
"tag push failed" message pointed at the wrong step — the failure was upstream of the push.

**Fix:** always supply an inline message on this repo:
`git tag -a <name> -m "<msg>" <commit>` (and `GIT_EDITOR=true` as a belt-and-braces guard).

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
