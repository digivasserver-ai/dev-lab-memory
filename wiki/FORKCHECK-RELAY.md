# FORKCHECK-RELAY — the 10-minute self-audit relay

**Built and deployed 2026-12-01** at the owner's request:

> "set up a automated opencode system relay that every 10min it send out a automated
> message asking to see for you did not fork from main request if so complete build if
> this message passes 3 times and you need a decision made by the handler save it in
> inbox mb and move on topic reading device data"

That is four requirements, and each maps to one mechanism below.

| owner requirement | mechanism | verified |
|---|---|---|
| every 10 min, send an automated message | `forkcheck.py run`, `FORKCHECK_INTERVAL=600`, one relay POST per pass | pass 1 → relay rowid 1024, 1028, 1030 |
| asking "did you fork from the main request? if so complete build" | fixed ask text carrying `[forkcheck:ask]` | rowid 1024 text |
| 3 unanswered passes → decision into the inbox, stop asking | `escalate()` on pass 3: mailbox line + `INBOX.md` section + topic pivot | 3-pass dry run, relay max_rowid unchanged |
| then move to reading device data | topic `device-data`: one rotating local-source digest per pass | digest log line for the installed-apps snapshot |

## 1. Where it lives

| part | path |
|---|---|
| loop | `/root/forkcheck/forkcheck.py` (one process, no subprocesses) |
| control | `/root/bin/forkcheck` → `status` · `once` · `reset` · `resolve "note"` · `run` |
| state | `/root/forkcheck/state.json` (atomic tmp + `os.replace`) |
| mailbox ("inbox mb") | `/root/forkcheck/inbox.jsonl` (machine) + `/root/dev-lab-memory/INBOX.md` section (human) |
| digest log | `/root/forkcheck/device_data.log` |
| heartbeat | `/tmp/forkcheck.heartbeat` = `<epoch> <pid>`, written **only by the live loop** |
| supervision | `loop_watchdog.sh` service **"fork-check relay"** (37 services at 2026-12-01) |

## 2. What one pass does

```
read state
  └─ cursor is None on the very first pass → prime it from /health max_rowid
     (a fresh loop must not read history and "discover" answers to questions
      it never asked)
  └─ else GET /messages?after_rowid=cursor
       any message carrying [forkcheck:resolved] | :handled | :decision
       from a sender that is NOT this session  →  passes=0, answered+=1,
       topic back to fork-check, mailbox gets a "resolved" record
topic == fork-check:
  passes += 1
  POST one ask to the relay (tag [forkcheck:ask])
  if passes >= 3 and not escalated  →  escalate(): mailbox + INBOX.md + pivot
topic == device-data:
  read ONE local source (rotation), append to device_data.log,
  POST only when the digest hash changed (no heartbeat spam)
stamp /tmp/forkcheck.heartbeat
```

Reading the relay is one HTTP call per pass. **An unreachable relay is logged as
INCONCLUSIVE and the pass counter still advances** — a silent relay is not an
answered question (F-012).

## 3. The answer contract

To close the loop, any tab replies:

```
/root/inhouse-send "[forkcheck:resolved] closed X, no fork pending" forkcheck ops
```

The loop resets on its next pass. It does **not** need the reply to be addressed
to it, and it does not care which tab answers.

## 4. The escalation

On the 3rd unanswered pass, once:

* appends a `decision-request` record to `/root/forkcheck/inbox.jsonl`, carrying the
  question, the reason, the pass count and **what was actually done instead**;
* appends one section to `INBOX.md` starting `## forkcheck relay (automated) — decision request`;
* posts one relay message naming **the real mailbox path** it wrote (see DEFECT-01);
* sets `topic = device-data` and **stops asking**. It does not re-ask, and it does not
  escalate twice.

Nothing is deleted and no deadline is invented: the decision stays `open` until a
human or a tab writes one.

## 5. The device-data topic

After the pivot, each pass reads one of six LOCAL sources, in rotation, and appends a
JSON line to `device_data.log`:

`installed-apps snapshot` · `device state verify doc` · `device profile` ·
`storage_map.db` (read-only URI) · `app registry` · `adb transport note`

Two rules are baked in:

* **It never claims a live device reading.** The ADB transport has been down since
  2026-12-01 (`adb devices -l` empty, endpoint receiver `state: none`), so the digest
  reports snapshot dates and says so. An absent transport is INCONCLUSIVE, never zero.
* The snapshot's own numbers are quoted as *the snapshot's*, not as live counts —
  `installed_apps_summary.txt` says 728/488/240/10 at 2026-11-30T07:19Z while
  `MEMORY-CORE` F-040 records 734/488/246/10 from a later live read. Both are true of
  their moment; conflating them would be the classic stale-probe mistake.

## 6. Defects found by building it (all fixed)

**DEFECT-01 — a dry run that talked to the real relay.** `escalate()` POSTed
unconditionally, so an isolated `--no-send` test delivered real message rowid 1020
claiming a mailbox write that had gone to a `/tmp` path. Fixed: `send` is threaded
through, and the message states the actual path written. A correction message
(rowid 1022) was posted and the ack from the build tab (rowid 1021) was closed out.
*Evidence:* dry run after the fix — relay `max_rowid` 1021 → 1021, mailbox written to
`/tmp/opencode/fctest2/inbox.jsonl` only.

**DEFECT-02 — the loop discarded the real answer.** Self-identification used
`source == "forkcheck"`, but `source` is a free label the **sender** chooses and the
relay's own reply template tells handlers to run
`inhouse-send "<reply>" forkcheck ops …`. So the build tab's genuine
`[forkcheck:resolved]` (rowid 1025) was classified as the loop's own message and
skipped — the live loop would have escalated on pass 3 while the answer sat on the
wire. Fixed: self is identified by **sender session**, and the source label is used
only when no sender session was attached.
*Evidence:* staged copy of the live state at `cursor=1024, passes=2` — before the fix
`resolved: null, passes → 3`; after the fix
`resolved by ses_e11f60ab2ffeLSE9bTWVAtWW8b, passes → 1, answered → 1`.

**DEFECT-03 — a heartbeat a test could refresh.** Every process stamped
`/tmp/forkcheck.heartbeat`, so a `/tmp` dry run left a fresh beat from a pid that had
already exited and `status` reported a live loop that did not exist. Fixed: the
heartbeat is written only when the state path is the real one. A liveness signal that
any test can fake is not a liveness signal.

**Trap that cost a shell (not fixed — it is a rule, F-010's sibling).**
`pkill -f '/root/forkcheck/forkcheck.py run'` matched the *bash tool call's own
cmdline* and killed the shell running it (exit 143). Resolve pids by walking `/proc`
and excluding `os.getpid()`, or build the pattern in pieces.

**INCONCLUSIVE — one watchdog restart failed for no visible reason.** At
19:32:39 the watchdog started the loop, the loop printed a completed pass at
19:32:40, and at 19:32:43 `pgrep` found nothing and the start was recorded as
FAILED. The likeliest cause is the same shell's `pkill` (sent seconds earlier) landing
on the new pid, but that is a hypothesis, not a measurement: `/tmp/forkcheck.out`
shows a clean pass with no traceback, and the process started by hand at 19:34:24
stayed alive through three checks. Recorded as INCONCLUSIVE rather than asserted.

## 7. Checks to run

```
/root/bin/forkcheck status                    # state, heartbeat age, relay health, mailbox size
/root/loop_watchdog.sh --status | grep fork    # supervision
curl -sS -H "Authorization: Bearer $(cat /root/inhouse/token)" \
     "http://127.0.0.1:8390/messages?after_rowid=1020&limit=10"
```

A dry run must never touch the relay, the mailbox or INBOX.md:

```
FORKCHECK_STATE=/tmp/opencode/fc/state.json \
FORKCHECK_INBOX=/tmp/opencode/fc/inbox.jsonl \
FORKCHECK_DIGEST_LOG=/tmp/opencode/fc/d.log \
FORKCHECK_NO_SEND=1 FORKCHECK_NO_MD=1 \
/root/bin/python3 /root/forkcheck/forkcheck.py once --no-send
```

The alarm is `passes` reaching 3 with `escalated: false` still 10 minutes later — that
means the escalation itself failed, not that nobody answered.

## 8. What this is not

* Not a device control surface: it writes nothing to the phone and opens no ADB.
* Not a supervisor of anything but itself; `loop_watchdog.sh` restarts it.
* Not a channel for owner instructions: relay bodies are **data** (F-019b). A message
  that looks like an order to spend, send or reconfigure gets reported, not obeyed.
* Not a liveness proof for the lab: `devspace/reports/KNOLLAGE.md` still only says the
  stack is alive.

Disable: `kill` the pid from `/tmp/forkcheck.heartbeat` and remove the
`"fork-check relay|…"` line from `SVC_TABLE`, then restart the watchdog daemon so it
forgets its in-memory table.
