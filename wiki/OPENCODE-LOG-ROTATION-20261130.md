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
