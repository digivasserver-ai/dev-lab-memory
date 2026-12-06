# Scope + evidence gates — two patterns taken from a rated repo, implemented here

**Owner doc for the two gates added 2026-10-08.** Source: the assessment in
`wiki/BUGBOUNTY-LAB101-ASSESSMENT.md` (`DevCop95/bugbounty-lab101`, rated 8/10 as a repo,
4/10 as something this lab can run). Its tooling does not work here, but two of its
*patterns* do, and this lab already had a problem each of them solves.

---

## 1. `devscope` — authorisation as a hard gate, not a warning

**Files:** `/root/devscope/devscope.py` (gate), `/root/devscope/devices.md` (scope file),
`/root/devscope/tests/test_devscope.py` (19 tests).

### The problem it solves
`AGENTS.md` already said "never select any device present — two devices share the ADB
bus", but nothing **enforced** it. Any script could force-stop an app or flip a
`settings put` on whichever device happened to be attached. A rule nobody checks is a
rule that fails silently.

### The design rules (each one is a defect class that does NOT happen)
| rule | what would break without it |
|---|---|
| out of scope is evaluated **first** | a target listed in both sections would depend on ordering |
| undocumented target = **denied** | "unknown" would quietly mean "allowed" |
| **no `--force`**, no env override, no y/n prompt | the gate becomes advisory the first time it is inconvenient |
| malformed scope file **refuses to parse** (rc=2) | a typo silently shrinks what is authorised |
| every denial names the scope file and the offending entry | nobody can act on a refusal they cannot read |

### Classes
| class | covers | requires |
|---|---|---|
| `read` | `info focus get shot burst waitfor record bufstart bufstop` | listed in `## In scope` |
| `state` | `url app text key tap hold swipe notif grant revoke shade qs home back start` | listed in `## In scope` |
| `destructive` | `stop put putf` | listed in `## In scope` **and** `## Authorised destructive` |

### How it is wired
`/root/android_ctl.sh` classifies **every** subcommand once, before the `case` dispatch,
and anything unrecognised defaults to `state` — so a future subcommand cannot slip past
the gate by simply being added to the dispatch table. Read-only commands stay ungated so
the diagnostic path keeps working with no device attached.

```
$ ADB=/tmp/gatetest/fake_rogue.sh /root/android_ctl.sh stop com.example
devscope: DENIED - 100.64.9.9:5555 is not listed in '## In scope' in /root/devscope/devices.md
devscope: 'stop' refused on '100.64.9.9:5555' (class destructive) - edit /root/devscope/devices.md if this is intended   (rc=3)

$ ADB=/tmp/gatetest/fake_tv.sh /root/android_ctl.sh stop com.example
devscope: DENIED - dvb99ob is in scope but NOT in '## Authorised destructive' ...          (rc=3)
$ ADB=/tmp/gatetest/fake_tv.sh /root/android_ctl.sh notif "t|b"      -> allowed (state)
$ ADB=/tmp/gatetest/fake_main.sh /root/android_ctl.sh stop com.example -> allowed (destructive, r12s)
```

Targets are resolved in order: `$ADB --target`, then `$ADB shell getprop
ro.product.device` (needed because `adb_tv.sh` has no `--target`), then the product of the
single attached transport. **If the target cannot be resolved the action is refused** —
unknown ≠ safe. VERIFIED 2026-10-08 with stub wrappers in `/tmp/gatetest/`.

### Bug the tests caught in my own parser
A bullet with nothing after it (`- `) was silently *skipped* by the entry regex, so a
truncated `## Authorised destructive` section would have quietly authorised less than it
looked like. It now raises with the line number. The gate's first `--list` run also
rejected my own `devices.md`, because I had written `- everything else # …` and a target
identifier cannot contain a space — the strict parser refusing a hand-written scope file
is the feature working, not a nuisance.

---

## 2. `check_evidence.sh` — don't commit raw evidence (or generator wreckage)

**Files:** `/root/check_evidence.sh`, `/root/devscope/tests/test_check_evidence.sh`
(18 tests).

### The problem it solves
`secret_scan` in the sync scripts only knows **token shapes**. The thing that leaks is
more often a screen capture, a `dumpsys`, a keystore — or a half-written temp file a
signal-36 kill left behind. The second case is not hypothetical:

> **DEFECT found by this gate on its first run:** the memory repo was tracking
> `sessions/terminal_98_20261002_080751.md.tmp.25644`, an `mkstemp`/`cp` leftover that a
> signal-36 kill had abandoned, committed by the mapper loop's `git add -A` and already
> **on both mirrors** (committed `67e6656`, 2026-10-08 12:22). Removed on 2026-10-08.

Root cause: `map_storage.sh`'s `copy_atomic()` writes `"$2.tmp.$$"`, `cp`, then `mv`. Its
cleanup `rm -f "$_tmp"` only runs when the process **survives** to fail — a kill leaves
nothing to clean up. The python `atomic_write()` is safe because it unlinks in a
`finally`.

### 2026-12-06: the rule was right, the scope was wrong

The gate blocked **two gated pushes in one session**, and both findings were the mapper's own
`sessions/terminal_*.md.tmp.<pid>` caught *mid-write* — untracked files milliseconds old that were
renamed seconds later. The rule says "temp/backup file must never be **tracked**", but the walk asked
the filesystem, not git, so a live writer and an abandoned leftover were indistinguishable.

Both sides were fixed:

- **`copy_atomic()`** now writes `${TMPDIR:-/tmp}/copy_atomic.$$.$RANDOM` and renames it into the repo.
  `/tmp` and the repo are the same f2fs rootfs here, so the rename stays atomic; a cross-device `mv`
  failure falls back to the old same-dir temp.
- **the gate** consults the index (`git ls-files -z`, one spawn) and separates three cases: **tracked**
  → always a finding; **untracked and older than 300 s** → a finding; **untracked and fresh** → a live
  writer, skipped. A file that vanishes between the walk and the `stat` is skipped, never aged: the
  first version of this patch routed `FileNotFoundError` into a generic `except OSError` that set age =
  301 s, which **manufactured a finding out of an empty read** — F-012, inside the gate itself.

This is not a weakening, and the controls say so. `--committed` mode extracts HEAD and treats every
path as tracked, so anything that *does* get committed is still refused before a push. Verified:
fresh untracked passes · backdated untracked blocks · tracked blocks even when fresh · a PNG renamed
to `.md` still caught by magic bytes · and five consecutive clean runs **through a live mapper pass**
(scan 4151).

### What it blocks
1. **temp/backup leftovers** — `.tmp`, `.tmp.<digits>`, `.bak-*`, `.swp`, `.orig`, `.rej`, `~`
2. **evidence artifacts by name/extension** — screenshots, APKs, dex/jar, sqlite DBs, logs,
   pcaps, keystores, archives, PDFs, ELF/native binaries, plus `dumpsys*`/`screenshot*`/
   `screenrecord*`/`bugreport*` by name
3. **binary magic bytes** — a renamed binary cannot pass an extension filter (PNG/JPEG/GIF/
   ELF/DEX/PK/SQLite/gzip/Java-class)
4. **device identifiers** — a **Luhn-valid** 15-digit IMEI-shaped run, and `ANDROID_ID=<16 hex>`

Near-misses that must keep working, and do: an 8-digit date, a port number, the documented
TV serial `G99GLO0CHOD00138042`, an IP, and a 64-hex certificate digest.

### How it is wired
`/root/check_evidence.sh <repo> [--quiet]` → rc 1 on any finding. Called in the **commit
path of both** `github_sync.sh` and `gitlab_sync.sh`, in the same place, plus a summary
line in their `--check` output. The two scripts must never diverge here, or one mirror
accepts what the other refuses.

A sweeper, `sweep_tmp_leftovers()`, also lives in **both** sync scripts and runs first: it
removes `*.tmp*` files older than 2 minutes (same "never stomp a live one" rule as
`clear_stale_lock`), so the wreckage of a kill is cleaned up instead of re-committed.

```
$ /root/github_sync.sh --check      → secret scan: clean / evidence gate: EVIDENCE FOUND
$ /root/github_sync.sh --push       → EVIDENCE GATE FAILED ... commit blocked (evidence)   (rc=1)
$ # after removing the file
$ /root/github_sync.sh --push       → rc=0
```

### Bug the tests caught in my own gate
The first version read 8 bytes for the magic check and then read the **rest** for the
identifier scan — silently dropping the first 8 bytes, so an IMEI or `ANDROID_ID` at the
very start of a file never matched. Now one read, then slice. This is the same shape as the
`rc=0`-over-failure family: the code ran, it just could not see what it was looking for.

---

## Running the tests

```
/root/bin/python3 /root/devscope/tests/test_devscope.py     # 19 tests
/root/devscope/tests/test_check_evidence.sh                 # 18 tests
```

Both fixture sets are written to a `mktemp` dir **outside** the memory repo: a probe file
inside the repo is untracked (so `git grep`-style checks pass vacuously) and would trip the
gate under test. That lesson is from the assessed repo's own test suite, whose must-BLOCK
cases initially passed for exactly that reason.

## The gap your token paste exposed (fixed 2026-10-08)

`secret_scan` in both sync scripts knew `ghp_`, `github_pat_`, `glpat-`, `sk-`, `Uzm8…` and
the `*_TOKEN=` shapes — and **nothing else**. A Hugging Face key (`hf_` + 32) or a Fireworks
key (`f_` + 32) would have sailed straight through into both mirrors. Found by pasting a
`f_`-shaped key into the session and then testing whether either gate would have caught it:
`NOT CAUGHT`, and the evidence gate reported `clean`.

Both patterns are now in `github_sync.sh` **and** `gitlab_sync.sh` (identical `PAT`, per the
never-diverge rule). Verified with 8 cases: real `f_…`, real `hf_…` and a real `ghp_…` all
BLOCK; the known-benign fixture, a redacted key, prose about the prefix, `HF_TOKEN=<…>` and
ordinary prose all PASS.

**The test itself had two bugs worth recording**, because both are the same failure family:
- I appended `_REAL` to the *known-benign* `ghp_abcdef…` fixture and expected a block. The
  benign fixture is stripped by `sed` **before** the rescan (documented behaviour), so
  nothing was left to match. A fixture that must be blocked cannot be built on top of one
  that is deliberately ignored.
- I wrote a "must allow" case that *contained* a real-shaped key inside a longer sentence.
  The gate blocked it — correctly. The fixture was wrong, not the gate: a secret-shaped run
  inside prose is still a secret-shaped run.

Lesson, same shape as the evidence-gate 8-byte bug: **the test's expectation is code too.**
Two of eight cases were wrong on the first run and both would have "passed" if I had not
stated the expectation before reading the result.

## Note on mirror order
The lab rule is GitHub first, GitLab last (each script pushes only its own remote).
`memory_sync.sh`/`savepoint.sh` handle that; a bare `github_sync.sh --push` during testing
leaves GitLab transiently behind, which `memory sync` then converges.
