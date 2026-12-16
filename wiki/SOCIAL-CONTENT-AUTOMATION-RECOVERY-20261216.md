# Social Content Automation Recovery (2026-12-16)

Status of the social-automation pipeline (`/root/marketing/`, social MCP, social listening; act gate present, services up). Three machine-level defects were found and fixed this session; three gates remain owner/human-gated or still unverified.

## Fixed this session (VERIFIED by command)

### DEFECT-70a: calendar.py NameError (content supply stalled since 2026-11-20)
- **Defect**: `/root/marketing/calendar.py:112` ran `existing.add(it["text"])` with `existing` never initialised (introduced by the 2026-11-19 edit at 16:15, one minute after the only successful run at 16:14). Reproduction: `grep -c "daily calendar rc=1" /tmp/marketing_loop.log` → 27 (0 rc=0 after the first run). The daily job failed every night; queue frozen at 12 items since 2026-11-19.
- **Fix**: initialise `existing = set()` (backup: `/root/marketing/calendar.py.bak-20261216-nameerror`).
- **Verification**: `/root/bin/python3 /root/marketing/calendar.py --days 2` → `added 12 item(s)`, rc=0; second run → `added 0 item(s)`, rc=0 (idempotent, slots deduped via `taken`). Queue now 24 items: 16 pending_approval, 8 draft.

### DEFECT-70b: fulfilment probe could never pass (gate falsely red 1744/1744)
- **Defect**: `/root/marketing/marketing_loop.py` probe success condition looked for `"response_code 0"` in `/root/bin/kazang menu` output; the Kazang CLI only surfaces `response_code` on failure (die() prints `response_code 8: Session expired...`). Success prints `balance:/products:/categories:` and exits 0. Reproduction: `grep -c "fulfilment probe: ok" /tmp/marketing_loop.log` → 0 vs `grep -c "fulfilment probe: expired"` → 1744, while `/root/bin/kazang menu` was healthy (balance 0.45, 257 products).
- **Fix**: probe now requires rc=0, no `response_code 8` marker, and a `products:` line with count > 0 (backup: `/root/marketing/marketing_loop.py.bak-20261216-probe`).
- **Verification**: probe run writes state `/tmp/marketing_kazang.state` = `ok` and logs `fulfilment probe: ok` (first-ever; loop restarted under supervision at pid 27016, probes ok afterwards).

### DEFECT-70c: tbp daemon cannot start (Xvfb :99 blocked)
- **Defect**: `Xvfb :99` fails with `SocketCreateListener() failed / server already running`; display :99 is held by something invisible to this layer (hidepid — ~115 of ~976 device processes visible). Displays :90-:98 and :100-:120 all start clean (tested).
- **Fix**: `XVFB_DISPLAY = ":99"` → `":97"` in `/root/termux-browser-pilot/src/browser.py` (backup `browser.py.bak-20261216-display99`) and `display=":99"` → `":97"` in `/root/termux-browser-pilot/src/pilot.py` (backup `pilot.py.bak-20261216-display99`).
- **Bonus fix**: Xvfb stdout/stderr were DEVNULL (silent exit = undiagnosable); now appended to `/tmp/tbp_xvfb.log` (also added `import time` for the log header).
- **Verification**: daemon started (PID 18662), `tbp status` reported `PID: 18662 / Browser: chromium / URL: about:blank` (later at https://x.com/).

## Remaining blockers (owner/human-gated or unverified)

- **Approval**: 16 items are `pending_approval`. Per `wiki/CONTENT-APPROVAL-CRITERIA.md`, approval is owner-only (or explicit field-manager delegation in writing); not auto-approved this session. 8 items remain `draft` (instagram/tiktok need image/video assets, by design).
- **Platform session logins** (last live read 2026-11-27 from the social MCP audit): facebook `logged_in: false`; x `logged_in: true`. This session's re-check: facebook confirmed logged out; x.com and tiktok gotos timed out from the headless browser (inconclusive); instagram not captured.
- **No post has ever succeeded**: zero `social_post_*` entries in the social MCP audit.log (last entry 2026-11-27).

## Evidence commands
- queue state: `/root/bin/python3 -c "import json;d=json.load(open('/root/artifacts/admin/social_queue.json'));from collections import Counter;print(Counter(i['status'] for i in d))"` → `Counter({'pending_approval': 16, 'draft': 8})`
- probe: `grep -c "fulfilment probe: ok" /tmp/marketing_loop.log` → 3
- calendar: `/root/bin/python3 /root/marketing/calendar.py --days 2` → `added 0 item(s)`
