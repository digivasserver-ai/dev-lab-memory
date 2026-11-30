# opencode.log rotation — configured AND enforced (2026-11-30, VERIFIED)

The lab's single largest uncontrolled file: `/root/.local/share/opencode/log/opencode.log`
reached **44,789,944 bytes** (42.7 MiB) with **no rotation policy at all** — `/etc/logrotate.d/`
held only `privoxy`. Recorded as a safe userspace opportunity earlier the same morning;
applied here.

## What was done, and what proves each step

| step | verification |
|---|---|
| installed `/etc/logrotate.d/opencode` | `size 32M`, `rotate 3`, `compress`, `delaycompress`, **`copytruncate`**, `create 0644`, `missingok`, `notifempty`. Dry run (`logrotate -d`) showed the intended sequence: copy → `.1`, then truncate |
| first rotation, run for real | `rc=0`; `opencode.log` 44,789,944 → **0 bytes**, `opencode.log.1` = 44,789,444 bytes preserved |
| the writers survived | all three holders of the fd alive and still holding it: pid 13203 `opencode serve --service`, pid 17166 `opencode`, pid 18966 `opencode serve --port 49375` |
| logging actually resumed | bounded 25 s window after rotation: **0 → 712 bytes**. This is the check that matters — `copytruncate` truncates under a live writer, and if the fd offset were broken the log would have stayed empty forever |
| policy is no longer dormant | **no cron in this proot** (`crontab: command not found`) and **systemd is not PID 1** (`System has not been booted with systemd as init system`), so `/usr/lib/systemd/system/logrotate.timer` can never fire. A policy nothing invokes is *configured but not enforced* — the exact trap this lab keeps finding. Enforcement added to `/root/map_storage.sh`, which the supervised `map_storage_loop.sh` re-invokes every 30 min, guarded by `command -v logrotate` + the policy's own `size 32M` threshold (a no-op until the log crosses it) |

## Why copytruncate and not `create`

The writers are long-lived supervised services that will not reopen the file. `create`
+ rename would leave all three fds pointing at the renamed inode, so the live log would
go silent while `.1` kept growing — silent failure with no error. `copytruncate` keeps
the same inode, so the fds stay valid; the price is a theoretical sparse-file issue that
this environment does not exhibit (measured: 712 bytes written to offset 0).

## The transferable lesson

`logrotate -d` proving the rule, a `.timer` unit existing on disk, and a policy file
being present are all **liveness, not capability**. Enforcement had to be wired to
something that actually runs. The same check now applies to every "policy" in this lab:
name the process that invokes it, or it is a wish.

## Wiring verification — COMPLETE (2026-11-30, after the full-cycle runs)

| claim | verification |
|---|---|
| the logrotate call inside `map_storage.sh` does not break the cycle | full run `rc=0`, scan 3381 written normally |
| it rotates when it should | already shown above: 44.8 MB → 0 + `.1` on the manual first run |
| it is a **no-op below the threshold** | log forced to a single test line, cycle re-run `rc=0`, `opencode.log` grew to 3,569 bytes and **`.1` was left untouched** — no gratuitous rotation |
| nothing was written to the memory repo | the log lives outside `/root/dev-lab-memory`, so rotation has no git surface |
| the writers keep appending | second window after the cycle: log grew again (2,399 bytes at 07:29, then 3,569) with all three fds still valid |

**End-to-end status at 2026-11-30 09:45Z: STILL NOT OBSERVED, and now with a measured rate.**
After ~2 h of live mapper cycles the log reached only **113,526 bytes** (opencode.log
113 KB, `.1` still the 44.8 MB from the manual first run), i.e. the wired path has never
been exercised above the threshold. Measured growth is ~**16 bytes/second**, so 32M is
about **2.4 days** away, not "will happen on its own" soon. Two consequences, both
recorded rather than guessed: (a) the `size 32M` threshold is effectively inert at this
write rate — a smaller threshold (say 8M) would prove the mechanism within days; (b) the
claim stays at *wired, dry-run-proven and no-op-verified below threshold*, explicitly
NOT end-to-end-proven. Nothing here is dead; it is unobserved, with a number attached.
