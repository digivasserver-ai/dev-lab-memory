#!/usr/bin/env python3
"""Single-process data probe for master_map.sh.

WHY THIS EXISTS
---------------
Signal 36 (SIGRTMIN+2) kills roughly 10-15% of processes that live longer than
~20ms, flat with duration. Measured 2026-10-06: 0/40 for `sleep 0.01`, 1/40 at
0.05s, 6/40 at 0.2s, 8% at 1s, 12% at 3s. Fast processes are effectively immune.

master_map.sh used to spawn ~60 processes per run (13 scripts x stat+cut, 5 x
tbl, ~10 git, ~6 config probes, df/uname/date/tail/tr/wc). At p=0.12 that is
P(at least one killed) = 1 - 0.88**60 = 99.97% - a near-guarantee, which is why
every single run needed the retry loop. Exposure scales with the NUMBER of
spawns, not their length, so the fix is fewer processes, not longer retries.

This module does every probe in ONE python process. The only remaining spawns are
the git subprocesses, which are unavoidable - but each is retried HERE, inside
python, where a signal-36 kill of the git child cannot take the prober with it
(the shell-level invariant: a retry must not be run by the thing it retries).

Output is tab-separated KEY<TAB>value, single-line, safe to read with a bash
read loop. Any probe that cannot produce a trustworthy answer emits INCONCLUSIVE
rather than an empty value that a caller would read as a match.
"""
import json
import os
import platform
import re
import shutil
import sqlite3
import subprocess
import sys
import time

REPO = "/root/dev-lab-memory"
DB = "/root/storage_map.db"
CFG = "/root/.config/opencode/opencode.jsonc"
LOOP_PIDFILE = "/tmp/map_storage_loop.pid"
INCONCLUSIVE = "INCONCLUSIVE (probe killed 3x - do not read as absent)"

# Single source of truth for the components table (was the SCRIPTS var in bash).
SCRIPTS = [
    "map_storage.sh", "map_storage_loop.sh", "map_mega.py", "mega_cli.py",
    "savepoint.sh", "github_sync.sh", "gitlab_sync.sh", "master_map.sh",
    "memory_sync.sh", "devlab_init.sh", "leak_scan.sh", "scrub_history.sh",
    "suse_mcp_check.sh", "opensuse_setup.sh",
]

# Reference repos: cloned under /root, tracked by the lab, but NOT owned by it and
# NOT part of the memory repo. They used to be invisible here - a hand-maintained
# line in a generated page, which is exactly the drift the generator exists to
# prevent. State needs real git, so this is a few extra spawns per repo, each
# retried in-process (same rule as the memory-repo probes below).
REF_REPOS = [
    ("Awesome-Android-Reverse-Engineering",
     "docs-only android RE awesome-list (user1342); refresh with git pull origin main"),
]

out = []


def emit(key, value):
    s = str(value).replace("\t", " ").replace("\r", " ").strip()
    out.append((key, s if s else "n/a"))


def git(*args, tries=3, want_empty=False, cwd=REPO):
    """Run git with retries. A signal-36 kill shows up as a negative
    returncode (-36) or empty stdout - both are treated as 'no answer', never as
    a successful empty result."""
    last = INCONCLUSIVE
    for attempt in range(tries):
        try:
            r = subprocess.run(
                ["git", "-C", cwd] + list(args),
                capture_output=True, text=True, timeout=120,
            )
        except Exception as e:  # timeout, ENOENT, ...
            last = "INCONCLUSIVE (%s)" % type(e).__name__
            time.sleep(2)
            continue
        if r.returncode == 0:
            v = r.stdout.strip()
            if v or want_empty:
                return v
            last = INCONCLUSIVE
        elif r.returncode < 0:
            # killed by a signal: -36 is our signal 36
            last = "INCONCLUSIVE (killed by signal %d)" % (-r.returncode)
        else:
            last = "INCONCLUSIVE (git rc=%d)" % r.returncode
        if attempt < tries - 1:
            time.sleep(2)
    return last


def human(n):
    for unit in ("B", "K", "M", "G", "T"):
        if n < 1024 or unit == "T":
            return ("%d%s" % (n, unit)) if unit == "B" else ("%.0f%s" % (n, unit))
        n /= 1024.0


def probe_ref_repos():
    """Live state of each tracked reference repo (branch, HEAD, dirty, upstream).

    A missing .git is reported as NOT CLONED rather than skipped, and a killed
    probe is reported as INCONCLUSIVE rather than "clean" - an empty result must
    never be read as good news (MEMORY.md invariant, see wiki/SIGNAL-36.md)."""
    emit("refrepo_count", len(REF_REPOS))
    for i, (name, note) in enumerate(REF_REPOS, 1):
        path = "/root/" + name
        emit("refrepo_%d_name" % i, name)
        emit("refrepo_%d_path" % i, path)
        emit("refrepo_%d_note" % i, note)
        if not os.path.isdir(os.path.join(path, ".git")):
            emit("refrepo_%d_state" % i, "NOT CLONED")
            continue
        branch = git("branch", "--show-current", cwd=path)
        head = git("rev-parse", "--short", "HEAD", cwd=path)
        dirty = git("status", "--porcelain", cwd=path, want_empty=True)
        up = git("rev-parse", "--abbrev-ref", "@{u}", cwd=path)
        ahead = git("rev-list", "--count", "@{u}..HEAD", cwd=path)
        if head.startswith("INCONCLUSIVE") or dirty.startswith("INCONCLUSIVE"):
            emit("refrepo_%d_state" % i, "INCONCLUSIVE (git probe killed - not 'clean')")
            continue
        parts = ["%s @ %s" % (branch if not branch.startswith("INCONCLUSIVE") else "?", head)]
        n_dirty = len([l for l in dirty.splitlines() if l.strip()])
        parts.append("clean" if n_dirty == 0 else "%d uncommitted file(s)" % n_dirty)
        if up and not up.startswith("INCONCLUSIVE"):
            parts.append("tracking %s" % up)
            if ahead.isdigit():
                parts.append("%s unpushed" % ahead)
        else:
            parts.append("no upstream")
        emit("refrepo_%d_state" % i, ", ".join(parts))


def main():
    # --- host / disk -------------------------------------------------------
    du = shutil.disk_usage("/")
    pct = int(round(100.0 * du.used / du.total)) if du.total else 0
    emit("rootfs", "%s/%s (%d%%)" % (human(du.used), human(du.total), pct))
    emit("arch", platform.machine())
    emit("ts", time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    osname = "unknown"
    try:
        with open("/etc/os-release") as f:
            m = re.search(r'^PRETTY_NAME="?([^"\n]+)"?', f.read(), re.M)
            if m:
                osname = m.group(1)
    except Exception:
        pass
    emit("osname", osname)

    # --- loop pid ----------------------------------------------------------
    try:
        with open(LOOP_PIDFILE) as f:
            emit("looppid", f.read().strip())
    except Exception:
        emit("looppid", "none")

    # --- component stat table (replaces 13 x stat + 13 x cut) --------------
    emit("scripts", " ".join(SCRIPTS))
    for s in SCRIPTS:
        p = "/root/" + s
        try:
            st = os.stat(p)
            # cut -d. -f1 equivalent
            emit("mtime_" + s, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)))
        except Exception:
            pass
    try:
        emit("dbsize", os.stat(DB).st_size)
    except Exception:
        emit("dbsize", "n/a")

    # --- reference repos (replaces the hand-maintained line) -----------------
    probe_ref_repos()

    # --- database counts (replaces 5 x tbl, each a python spawn) ----------
    try:
        c = sqlite3.connect(DB)
        for t in ("scans", "disks", "files", "sessions", "mega_files"):
            try:
                emit("n_" + t, c.execute("select count(*) from %s" % t).fetchone()[0])
            except Exception:
                emit("n_" + t, "n/a")
        try:
            r = c.execute("select id,ts from scans order by id desc limit 1").fetchone()
            emit("lastscan", "%s @ %s" % (r[0], r[1]) if r else "n/a")
        except Exception:
            emit("lastscan", "n/a")
        try:
            r = c.execute("select scan_id,ts from mega_files order by scan_id desc limit 1").fetchone()
            emit("lastmega", "%s @ %s" % (r[0], r[1]) if r else "n/a")
        except Exception:
            emit("lastmega", "n/a")
        c.close()
    except Exception:
        for t in ("scans", "disks", "files", "sessions", "mega_files"):
            emit("n_" + t, "n/a")
        emit("lastscan", "n/a")
        emit("lastmega", "n/a")

    # --- git (only unavoidable spawns; each retried in-process) ------------
    emit("remote", git("remote", "get-url", "origin"))
    emit("branch", git("branch", "--show-current"))
    emit("upstream", git("rev-parse", "--abbrev-ref", "@{u}"))
    emit("revcount", git("rev-list", "--count", "HEAD"))
    emit("pendcommits", git("rev-list", "--count", "@{u}..HEAD"))

    st = git("status", "--porcelain", want_empty=True)
    # A clean tree returns "" from git() with want_empty=True - that is a REAL zero,
    # not a missing answer. Emitting st directly turned every clean savepoint into
    # "pending: n/a uncommitted file(s)". Only the INCONCLUSIVE sentinel means no answer.
    if st == "":
        emit("pendfiles", 0)
    elif st.startswith("INCONCLUSIVE"):
        emit("pendfiles", st)
    else:
        dirty = [l for l in st.splitlines() if l.strip()]
        # MASTER_MAP.md is written by this generator, so it is always dirty until the
        # mapper's next commit. Counting it made every page say "pending: 1", i.e. the
        # page reported itself as work in progress. Exclude only that file.
        # NB: git() .strip()s stdout, which removes the leading space of the porcelain
        # "XY PATH" prefix - so split() the status letter off instead of slicing l[3:].
        dirty = [l for l in dirty
                 if l.split(maxsplit=1)[-1].strip() != "MASTER_MAP.md"]
        emit("pendfiles", len(dirty))

    tags = git("tag")
    emit("tags", " ".join(tags.splitlines()[-3:]) if tags and not tags.startswith("INCONCLUSIVE") else tags)

    # --- opencode config (replaces 3 python spawns) ------------------------
    try:
        raw = open(CFG).read()
        # JSONC is not JSON. Full-line // comments were already stripped, but
        # the file also ends a section with a trailing comma ("}," + "}" at
        # line 227, found 2026-10-11) - legal JSONC, fatal to json.loads, and
        # it made every 6b line on MASTER_MAP read "n/a (JSONDecodeError)".
        # Strip trailing commas before } or ] as well.
        s = re.sub(r"^\s*//.*$", "", raw, flags=re.M)
        cfg = json.loads(re.sub(r",(\s*[}\]])", r"\1", s))
        instr = cfg.get("instructions", [])
        refs = cfg.get("references", {})
        emit("instr_n", "%d always-on" % len(instr))
        emit("ref_n", "%d on-demand references" % len(refs))
        emit("always_on", " | ".join(
            p if p == CFG else os.path.basename(p) for p in instr))
        emit("on_demand", ", ".join(sorted(refs.keys())))
    except Exception as e:
        for k in ("instr_n", "ref_n", "always_on", "on_demand"):
            emit(k, "n/a (%s)" % type(e).__name__)

    for k, v in out:
        sys.stdout.write("%s\t%s\n" % (k, v))


if __name__ == "__main__":
    main()