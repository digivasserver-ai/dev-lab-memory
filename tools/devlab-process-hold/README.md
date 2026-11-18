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
| `boot-10-devlab` | `~/.termux/boot/10-devlab` — starts keeper + guard at OS boot |

Install: copy each file to its install path, `chmod 755` the three `.sh` files,
then run `sh ~/devlab_apply_hardening.sh` in an interactive Termux shell.
`run-as com.termux` is not usable (package not debuggable), so this cannot be
done from adb or from inside proot.

Runtime status 2026-11-18: files staged in Termux and syntax-checked; **the
one-shot applier had not yet been run** at the time of this commit. The owner
doc `wiki/TERMUX-PROCESS-HOLD.md` records the verified chain, failure modes and
Samsung UI steps; update its status line after the applier output is checked.
