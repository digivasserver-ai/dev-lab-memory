#!/bin/bash
# PATENT APPLICATION IN PREPARATION (NOT YET FILED): Evidence-gated commit/check system
# Patent owner: Digivas Connect
# No application number yet - provisionals in preparation

#!/bin/bash

# signal 36 = BIONIC_SIGNAL_PROFILER (traced_perf); SIG_IGN cannot be reset by children
trap '' 36
# check_evidence.sh — refuse to commit raw evidence into the memory repo.
#
# Pattern stolen from `DevCop95/bugbounty-lab101` (`scripts/check-sensitive-files.sh`,
# wired into their CI as "Reject tracked raw evidence"), rated 8/10 in
# wiki/BUGBOUNTY-LAB101-ASSESSMENT.md. The transferable idea: a secret scan is not enough,
# because the thing that leaks is often not a token - it is a screen capture, a dumpsys, a
# keystore, or a half-written temp file that a generator left behind.
#
# THIS FOUND A REAL DEFECT ON ITS FIRST RUN: the repo was tracking
# `sessions/terminal_98_20261002_080751.md.tmp.25644`, an mkstemp leftover committed by
# `git add -A` after a signal-36 kill. That is exactly the shape this gate exists for.
#
# What it blocks:
#   1. temp/backup leftovers  - .tmp, .tmp.<digits>, .bak-*, *.swp, *.orig, *.rej, ~
#   2. evidence artifacts     - screenshots, APKs, dex/jar, sqlite DBs, logs, pcaps,
#                               keystores, archives, pdfs, ELF/native binaries
#   3. binary content by magic - a renamed binary cannot sneak past an extension filter
#   4. device identifiers     - a Luhn-valid 15-digit IMEI, ANDROID_ID=<16 hex>
# The existing `secret_scan` in the sync scripts still owns token shapes; the two are
# complementary and BOTH must run, in BOTH sync scripts, or one mirror accepts what the
# other refuses.
#
# Usage:  /root/check_evidence.sh [REPO_DIR] [--quiet] [--committed]
# Exit:   0 clean, 1 evidence found (caller must not commit), 2 usage/IO error.
set -u

# --- arguments (flags in any order; keeps the old "<repo> --quiet" form working) ---
REPO_DIR=""
QUIET=0
COMMITTED=0
for _a in "$@"; do
  case "$_a" in
    --quiet) QUIET=1 ;;
    --committed) COMMITTED=1 ;;
    -h|--help) sed -n '27,29p' "$0"; exit 0 ;;
    -*) echo "check_evidence: unknown option: $_a" >&2; exit 2 ;;
    *) if [ -z "$REPO_DIR" ]; then REPO_DIR="$_a";
       else echo "check_evidence: too many arguments" >&2; exit 2; fi ;;
  esac
done
[ -n "$REPO_DIR" ] || REPO_DIR="/root/dev-lab-memory"
[ -d "$REPO_DIR" ] || { echo "check_evidence: $REPO_DIR is not a directory" >&2; exit 2; }

# --- --committed: scan the COMMITTED tree (HEAD), not the working tree ---------
# WHY (2026-11-17): the push-only reconcile mode pushes HEAD and commits NOTHING.
# The working tree at that moment can contain a transient mkstemp leftover - the
# mapper's own `sessions/terminal_*.md.tmp.<pid>`, being written RIGHT NOW - and the
# old working-tree scan blocked a push of already-committed, already-scanned content
# (VERIFIED 2026-11-17: `gitlab_sync.sh --push-only` aborted with "push-only blocked
# (evidence)" on a temp-leftover finding while both mirrors were already at the same
# commit). A file that IS committed must still be caught, so the scope is changed to
# the tree the push will actually carry: HEAD, materialised with `git archive`
# (one spawn - exposure is process COUNT, see wiki/SIGNAL-36.md).
SCAN_DIR="$REPO_DIR"
if [ "$COMMITTED" -eq 1 ]; then
  [ -d "$REPO_DIR/.git" ] || { echo "check_evidence: --committed needs a git repo at $REPO_DIR" >&2; exit 2; }
  SCAN_DIR=$(mktemp -d /tmp/check-evidence.XXXXXX 2>/dev/null) || { echo "check_evidence: mktemp failed" >&2; exit 2; }
  chmod 700 "$SCAN_DIR"
  if ! git -C "$REPO_DIR" archive HEAD 2>/dev/null | tar -x -C "$SCAN_DIR" 2>/dev/null; then
    rm -rf "$SCAN_DIR"
    echo "check_evidence: could not materialise HEAD (empty repo or git failure)" >&2
    exit 2
  fi
  trap 'rm -rf "$SCAN_DIR"; [ -n "$TRACKED_FILE" ] && rm -f "$TRACKED_FILE"' EXIT
fi

# The index, for the temp-leftover rule (see the header comment inside the python block).
TRACKED_FILE=""
CE_TRACKED_ALL=0
if [ "$COMMITTED" -eq 1 ]; then
  CE_TRACKED_ALL=1               # a tree extracted from HEAD is tracked by construction
elif [ -d "$REPO_DIR/.git" ]; then
  TRACKED_FILE=$(mktemp /tmp/ce-tracked.XXXXXX 2>/dev/null)
  if [ -n "$TRACKED_FILE" ]; then
    git -C "$REPO_DIR" ls-files -z > "$TRACKED_FILE" 2>/dev/null || : > "$TRACKED_FILE"
    trap '[ -n "$TRACKED_FILE" ] && rm -f "$TRACKED_FILE"' EXIT
  fi
fi

# One python process does everything (filename rules, magic bytes, identifier regex).
# Signal 36 kills ~15% of short-lived processes here, and exposure scales with the NUMBER of
# spawns, not their length - so this is deliberately a single child, not a find + grep + xargs
# pipeline. See wiki/SIGNAL-36.md.
CE_TRACKED_FILE="$TRACKED_FILE" CE_TRACKED_ALL="$CE_TRACKED_ALL" \
/root/bin/python3 - "$SCAN_DIR" "$QUIET" <<'PYEOF'
import os
import re
import sys
import time

repo, quiet = sys.argv[1], sys.argv[2] == "1"

# ---- 0. what is TRACKED ------------------------------------------------------
# The temp-leftover rule below exists to stop a `git add -A` carrying a generator's
# mkstemp leftover (an audit.jsonl.tmp, a session .tmp.<pid>) into a mirror. That is a
# statement about files that could be COMMITTED, so it asks the index.
#
# WHY (2026-12-06): without this, the walk flagged the mapper's own in-flight
# `sessions/terminal_*.md.tmp.<pid>` as evidence while it was mid-write, and blocked two
# gated pushes in one session. A file that is 12 ms old, untracked, and about to be
# renamed is a live writer, not evidence. Three outcomes now:
#   tracked                       -> always a finding (unchanged, the dangerous case)
#   untracked and older than N s  -> a finding (a genuine leftover, the 2026-11-13 case)
#   untracked and fresh           -> ignored (a generator mid-write)
# This is not a weakening: --committed mode scans HEAD and treats every path as tracked,
# so anything that does get committed is still caught before a push.
CE_TRACKED_ALL = os.environ.get("CE_TRACKED_ALL") == "1"
TRACKED = set()
_tf = os.environ.get("CE_TRACKED_FILE") or ""
if not CE_TRACKED_ALL and _tf and os.path.exists(_tf):
    try:
        with open(_tf, "rb") as _fh:
            TRACKED = {p.decode("utf-8", "surrogateescape") for p in _fh.read().split(b"\0") if p}
    except OSError:
        TRACKED = set()

TEMP_GRACE_SECONDS = 300  # an untracked temp file younger than this is a live writer

# ---- 1. filename rules ----------------------------------------------------
TEMP_SUFFIX = re.compile(
    r"(\.tmp|\.tmp\.[^./]+|\.sw[op]|\.orig|\.rej|\.bak[-_][^./]*|~|\.[0-9]{4,})$"
)
EVIDENCE_EXT = re.compile(
    r"\.(png|jpe?g|gif|bmp|webp|ico|apk|aab|dex|jar|war|zip|tar|tgz|gz|bz2|xz|7z|"
    r"db|sqlite3?|log|pcapng?|jks|keystore|p12|pfx|pdf|bin|so|o|a|class|dylib)$",
    re.I,
)
EVIDENCE_NAME = re.compile(r"(^|/)(dumpsys|screenshot|screenrecord|bugreport)[^/]*$", re.I)

# ---- 2. binary magic (first bytes) ---------------------------------------
MAGIC = [
    (b"\x89PNG\r\n\x1a\n", "PNG image"),
    (b"\xff\xd8\xff", "JPEG image"),
    (b"GIF87a", "GIF image"),
    (b"GIF89a", "GIF image"),
    (b"\x7fELF", "ELF binary"),
    (b"dex\n", "DEX bytecode"),
    (b"PK\x03\x04", "ZIP/JAR/APK container"),
    (b"SQLite format 3\x00", "SQLite database"),
    (b"\x1f\x8b", "gzip archive"),
    (b"\xca\xfe\xba\xbe", "Java class / Mach-O fat binary"),
]

# ---- 3. device identifiers (deliberately narrow) -------------------------
IMEI = re.compile(r"(?<!\d)(\d{15})(?!\d)")


def luhn_ok(digits: str) -> bool:
    total, alt = 0, False
    for ch in reversed(digits):
        d = ord(ch) - 48
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0


ANDROID_ID = re.compile(r"(?i)\bANDROID_ID\s*[=:]\s*[0-9a-f]{16}\b")
MAX_SCAN_BYTES = 4 * 1024 * 1024

findings = []
files = []
for root, dirs, names in os.walk(repo):
    dirs[:] = [d for d in dirs if d != ".git"]
    for name in names:
        files.append(os.path.join(root, name))

for path in sorted(files):
    rel = os.path.relpath(path, repo)
    name = os.path.basename(path)

    if TEMP_SUFFIX.search(name):
        is_tracked = CE_TRACKED_ALL or (rel in TRACKED)
        if is_tracked:
            findings.append(("temp-leftover", rel, "temp/backup file must never be tracked"))
            continue
        try:
            age = time.time() - os.path.getmtime(path)
        except FileNotFoundError:
            # It vanished between the walk and the stat: a generator finishing its rename.
            # "Gone" is not "old", and an empty read must never become a finding (F-012).
            continue
        except OSError:
            findings.append(("temp-leftover", rel,
                             "temp file could not be inspected (permission?)"))
            continue
        if age > TEMP_GRACE_SECONDS:
            findings.append(("temp-leftover", rel,
                             "untracked temp file left behind (%ds old)" % int(age)))
            continue
        continue
    if EVIDENCE_EXT.search(name):
        findings.append(("evidence-extension", rel, "binary/evidence artifact"))
        continue
    if EVIDENCE_NAME.search(rel):
        findings.append(("evidence-name", rel, "raw capture name"))
        continue

    try:
        size = os.path.getsize(path)
        if size > MAX_SCAN_BYTES:
            continue
        with open(path, "rb") as fh:
            data = fh.read(MAX_SCAN_BYTES)
    except OSError:
        continue

    # ONE read, then slice. An earlier version did fh.read(8) for the magic check and then
    # fh.read(MAX) for the text scan - which silently DROPPED the first 8 bytes, so an IMEI
    # or ANDROID_ID at the very start of a file never matched. The identifier tests caught it.
    head = data[:8]
    for magic, label in MAGIC:
        if head.startswith(magic):
            findings.append(("binary-magic", rel, label))
            break
    else:
        text = data.decode("utf-8", "replace")
        for match in IMEI.finditer(text):
            if luhn_ok(match.group(1)):
                findings.append(("device-id", rel, "Luhn-valid 15-digit IMEI-shaped run"))
                break
        m = ANDROID_ID.search(text)
        if m:
            findings.append(("device-id", rel, "ANDROID_ID assignment"))

if findings:
    print("EVIDENCE GATE FAILED - not committing (%d finding(s)):" % len(findings))
    for kind, rel, detail in findings:
        print("  %-18s %s  (%s)" % (kind, rel, detail))
    print("These are generator leftovers or raw captures. Remove them, then re-sync.")
    sys.exit(1)

if not quiet:
    print("evidence gate: clean (%d file(s) scanned)" % len(files))
sys.exit(0)
PYEOF
