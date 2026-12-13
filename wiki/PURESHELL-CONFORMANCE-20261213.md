# PureShell conformance scoreboard (2026-12-13, updated after the parser rewrite)

Harness: `conformance/run.py` — feeds each case to the shell on stdin, strips the
`$ ` prompt, compares stdout exactly. 18 cases.

## Results (VERIFIED by execution, 2026-12-13 ~19:30Z)

| shell | score |
|---|---|
| host `/bin/sh` (baseline) | **18/18** |
| bundled custom shell, tag `v1.2.0-rc4` (`ac30b01`) | **18/18** |

The bundled shell scored **5/18** before the parser rewrite (`47f56f0`). That number was
honest at the time and is superseded, not hidden: the pre-rewrite shell was a
fork/execvp/waitpid loop with `cd`/`pwd`/`exit` only.

## On-device verification (VERIFIED through the real PTY input path)

Installed the HEAD build (`app-debug.apk`, 978,789 B; asset `assets/bin/sh` 32,136 B),
launched `MainActivity`, typed through `input text` and read `files/pty_raw.log`:

| command | device output |
|---|---|
| `echo PIPE_TEST\|tr A-Z a-z` | `pipe_test` |
| `x=41; echo $((x+1))` | `42` |
| `echo $(uname -s)` | `Linux` |
| `var=world; echo "hello $var" \| tr a-z A-Z` | `HELLO WORLD` |

So pipeline, arithmetic, command substitution, variable expansion and quoting are
verified on the physical SM-S721B (r12s), not only host-side.

## Bootstrap defect found in the same pass (FIXED, `0b96e21`)

The installed APK carried the 32,136-byte shell but the extracted binary on disk was
still **11,144 bytes** — the pre-rewrite build. `Bootstrap` gated extraction on a stamp
file it never wrote, so it re-extracted on every session start and the disk binary could
lag the packaged asset. It now stamps `SHA-256:size` of the asset and re-extracts when
that changes. Gate line added to `tools/verify_measurements.sh`.

## Interpretation

18/18 measures the bundled shell's surface **on this 18-case harness**, not the terminal
or PTY layer, and not POSIX certification: there is no job control and no globbing. Use
`/system/bin/sh` (mksh) mode for full POSIX behaviour.

## Reproduce

```sh
/root/bin/python3 /root/pureshell/conformance/run.py /bin/sh host-sh-baseline
/root/bin/python3 /root/pureshell/conformance/run.py /root/pureshell/app/src/main/assets/bin/sh bundled-custom
```

Both paths are absolute-ised by the harness (a relative path used to fail because cases
run with `cwd=/tmp`). Source `shell.c` at this record: 1,173 lines / 38,178 bytes;
binary 32,136 bytes, entry `0x1d20`.
