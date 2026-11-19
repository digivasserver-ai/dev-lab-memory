# tmux — terminal multiplexer (available + configured 2026-11-18)

## Status
- **Installed**: `/usr/bin/tmux` v3.8 (openSUSE package, aarch64) — was already installed but `/run/tmux` directory was missing, causing all tmux commands to fail with "couldn't create directory /run/tmux/0".
- **Fixed**: created `/run/tmux` (mode 1777) and added creation to `/root/.profile` (guarded) and `/root/boot_tasks.sh`.
- `/run` is on f2fs (not tmpfs), so `/run/tmux` persists across reboots.

## Persistent session
- **Session name**: `devlab` — created 2026-11-18, 1 window, runs a login shell.
- Attach: `tmux attach -t devlab`
- Detach: `Ctrl+B d`
- Kill: `tmux kill-session -t devlab`

## SSH access (key auth verified)
From any tailnet device or this host:
```bash
# Interactive shell with tmux attach
ssh -t -p 2222 -i <key> root@100.76.192.70 'tmux attach -t devlab || tmux new -s devlab'

# From this host
ssh -t -i /root/.ssh/id_ed25519_labsh -o BatchMode=yes -p 2222 root@100.76.192.70 'tmux attach -t devlab || tmux new -s devlab'
```

## Notes
- No tmux/screen/dtach/abduco was available before; tmux 3.8 was installed but non-functional due to missing `/run/tmux`.
- `digishell` (`--digishell`) is the interactive-shell state-lift tool (separate from tmux); see `wiki/DIGISHELL.md`.
- tmux sessions are independent of OpenCode sessions — they provide persistent shell access over SSH.
## Update 2026-11-19 — sshd was down; boot guard added

- **VERIFIED 2026-11-19**: `tmux 3.8` installed, `/run/tmux` exists, but the tmux **server/session was absent** (`tmux ls` → `error connecting to /run/tmux/tmux-0/default`). Created the persistent `devlab` session (`tmux new-session -d -s devlab` with `TMUX_TMPDIR=/run/tmux`).
- **CORRECTION**: a first probe read `/proc/net/tcp` and got `Permission denied`; it was reported as "no listener". That was **INCONCLUSIVE**, not absent. A direct socket connect proved the real state: `127.0.0.1:2222` and `100.76.192.70:2222` both returned `ConnectionRefusedError` — no sshd listening.
- **VERIFIED**: `/sbin/sshd` present, `sshd -t` rc 0, host keys present. Started `setsid nohup /sbin/sshd -f /etc/ssh/sshd_config -D`; socket test then returned `SSH-2.0-OpenSSH_10.6`.
- **VERIFIED end-to-end**: `ssh -i /root/.ssh/id_ed25519_labsh -p 2222 root@127.0.0.1 'tmux ls'` → `SSH_OK` + `devlab: 1 windows`. Direct `tmux attach` from a non-TTY tool fails with `open terminal failed: not a terminal` — expected, not a session fault.
- **Gap fixed**: neither sshd nor the tmux server is in `loop_watchdog.sh` `SVC_TABLE`. Added an idempotent guard to `/root/boot_tasks.sh` (backup `/root/boot_tasks.sh.bak-20261119-tmuxsshd`) that starts sshd and ensures the `devlab` session at boot. `bash -n` OK. Note: an SSH-triggered `tmux attach` still needs a TTY (`ssh -t`).
