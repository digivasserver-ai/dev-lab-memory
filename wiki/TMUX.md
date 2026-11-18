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