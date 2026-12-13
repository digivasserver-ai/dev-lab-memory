# PureShell conformance scoreboard (2026-12-13, initial)

Harness: `/root/pureshell/conformance/run.py` — feeds each case to the shell on stdin,
strips the `$ ` prompt, compares stdout exactly. 18 cases.

## Results (VERIFIED by execution)

| shell | score |
|---|---|
| host `/bin/sh` (baseline) | **18/18** |
| bundled custom shell (`assets/bin/sh`) | **5/18** |

## Bundled passes

- `echo-basic`, `echo-empty`, `pwd`, `exit-0`, `external-ls` (non-empty output, rc=0)

## Bundled failures (honest list)

- `cd-root` — `cd /` then prompt/exit handling differs from expected empty output (builtin exists; harness expectation is strict)
- `semicolon` (`;` sequencing) — not implemented
- `and` / `or` (`&&`, `||`) — not implemented
- `pipe` (`|`) — not implemented
- `redirect` (`>`) — not implemented
- `var` (assignment + `$X` expansion) — not implemented
- `quote-s` / `quote-d` (quote handling) — not implemented
- `arith` (`$(( ))`) — not implemented
- `cmdsub` / `backtick` (`$( )`, `` ` ` ``) — not implemented
- `empty-line` — recorded fail (prompt/output artifact under investigation)

## Interpretation

The bundled shell is a fork/execvp/waitpid loop with `cd`/`pwd`/`exit` builtins.
It is **not** a POSIX shell and must never be claimed as one. The 5/18 is the honest
starting point; the failure list above is the roadmap, ordered by user impact:
quoting → variables → `;`/`&&`/`||` → pipes/redirection → substitution → arithmetic.

Baseline host `/bin/sh` scores 18/18 on the same harness, which validates the harness
itself (prompt-stripping and comparison logic).

## Reproduce

```sh
/root/bin/python3 /root/pureshell/conformance/run.py /bin/sh host-sh-baseline
/root/bin/python3 /root/pureshell/conformance/run.py /root/pureshell/app/src/main/assets/bin/sh bundled-custom
```

Cached copy of this harness run is in the pureshell repo at `conformance/run.py`.
App pin: memory `03857b278` (tag `v1.2.0-rc1`); project `0bbca94` (tag `v1.2.0-rc1`, dereferenced; pre-rewrite `f73480e`/`2716398`).
