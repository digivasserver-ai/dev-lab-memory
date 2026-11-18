# devlab-supervisor — 4-tab console + non-conflicting supervisor

Mirrored copies of `/root/devlab_supervisor.py` and `/root/devlab_tui.py`
(`cmp`-verified at install time). Owner doc: `wiki/DEVLAB-TUI.md`.

**The guard is the point.** `devlab_supervisor.py` refuses to manage any service
already owned by `loop_watchdog.sh`. Two `restart_policy=always` supervisors over
one process set restart-loop each other, and a second `whatsapp serve` causes
`StreamReplaced`. Do not remove the guard.

Run with the venv interpreter (textual lives there; the uv-managed system
interpreter rejects `pip install` under PEP 668):

```bash
/root/venvs/devlab-tui/bin/python /root/devlab_tui.py --check
/root/venvs/devlab-tui/bin/python /root/devlab_supervisor.py --selftest
```

Rebuild the venv: `python3 -m venv /root/venvs/devlab-tui && \
/root/venvs/devlab-tui/bin/python -m pip install textual`
