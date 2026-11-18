# devlab-process-hold — mirrored copies of the Termux-side supervision scripts

These are byte-for-byte copies (VERIFIED 2026-11-18 with `cmp`) of the scripts
that live in the Termux app's private home. They are kept here so the process
hold can be rebuilt after a wipe; `/data/data/com.termux/files/home/` is NOT
in any mirror.

| repo file | install path |
|---|---|
| `keepalive.sh` | `~/devlab_keepalive.sh` — outermost watcher, revives the proot stack |
| `keeper_guard.sh` | `~/devlab_keeper_guard.sh` — watches the keeper (new 2026-11-18) |
| `apply_hardening.sh` | `~/devlab_apply_hardening.sh` — one-shot applier |
| `boot-00-wakelock` | `~/.termux/boot/00-wakelock` — acquires the wake lock at OS boot |
| `boot-10-devlab` | `~/.termux/boot/10-devlab` — starts keeper + guard at OS boot |
| `boot-20-devlab-ensure` | `~/.termux/boot/20-devlab-ensure` — boot-time idempotent self-heal |

Install: copy each file to its install path and `chmod 755` every one of them —
the three `.sh` files **and** the boot entries (Termux:Boot execs them directly,
so a lost exec bit silently disables the whole hold). Then either reboot, or run
`sh ~/devlab_apply_hardening.sh` in an interactive Termux shell.
`run-as com.termux` is not usable (package not debuggable), so this cannot be
done from adb or from inside proot.

Runtime status 2026-11-18 ~10:05Z: all files staged in Termux and syntax-checked;
`20-devlab-ensure` installed into the boot dir (VERIFIED byte-identical via `cmp`).
**The one-shot applier still had not been run** at the time of this commit — the
live keeper is the pre-patch instance (pidfile written 07:03:38, patch landed
09:02) and no guard process/pidfile/log exists (VERIFIED 09:58Z). Closing it needs
either `sh ~/devlab_apply_hardening.sh` in Termux or a reboot, at which point
`10-devlab` + `20-devlab-ensure` start and re-check the patched keeper and guard.
The owner doc `wiki/TERMUX-PROCESS-HOLD.md` records the verified chain, failure
modes and Samsung UI steps; update its status line after the applier output is checked.
