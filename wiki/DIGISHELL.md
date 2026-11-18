# DIGISHELL — lift child-shell state changes into the interactive shell

**Added**: 2026-11-18 (RECORDED, user-reported implementation) · **Profile sourcing updated**: 2026-11-18 (VERIFIED)

## Purpose
`cmd --digishell` runs a command in a child shell and lifts its `cd` / `export` / `alias` changes back into the interactive shell at the next prompt. This avoids having state-changing commands executed directly in the interactive shell (a crash or `exit` cannot kill the parent shell).

## Components
| piece | path | role |
|---|---|---|
| child runner | `/root/bin/digishell_child.sh` | runs the command in a child bash (so a crash or `exit` can't kill the interactive shell), replays the parent's aliases into it, then writes a mode-600, shell-quoted delta snippet atomically |
| interactive hook | `/root/.bashrc` | `PROMPT_COMMAND` applies the snippet; a DEBUG trap (with `extdebug`, which does not leak into child processes) intercepts a trailing `--digishell` and skips the original command |
| login-shell sourcing | `/root/.profile` | guarded line added (VERIFIED 2026-11-18): `[ -r ~/.bashrc ] && . ~/.bashrc` so login shells (`bash -l`) load the hook |

## Usage
```bash
cd /some/dir --digishell
export TOKEN=abc --digishell
alias foo='echo bar' --digishell
digishell cd /var            # explicit form, same effect
```

## Verified behavior (RECORDED, user-reported "Verified in a real pty")
- `cd /tmp --digishell` → prompt and `pwd` both `/tmp`
- `export DSVAR=hello --digishell` → `$DSVAR = hello`
- `alias zzq='echo zq-works' --digishell` → `zzq` works
- `exit --digishell` → interactive shell survives; failed `cd /nonexistent` → parent stays put
- `echo x --digishell | cat` → pipeline untouched (never split), no leftovers in `/tmp`

## Limits (by design)
- **Solo commands only**, verified against the history line; pipelines/lists/`;` chains are left alone so they can't be broken.
- **Exit status:** after an intercepted command `$?` is 0 — bash can't carry a skipped command's status; the child's stderr still shows failures.
- **Interactive-shell feature:** non-interactive shells and the agent's own tool calls don't load the hook.
- `/root/.profile` now sources `.bashrc` when readable (guarded), so login shells load it (added 2026-11-18 at owner request).
- **Disable in a session:** `trap - DEBUG; shopt -u extdebug`.

## Notes
- Snippet/state files are mode-600 and written atomically by the child script (per implementation description).
- This is an interactive convenience for lifting `cd`/`export`/`alias` effects; it does not replace running commands normally when full shell semantics (pipelines, `$?`, non-interactive context) are required.
