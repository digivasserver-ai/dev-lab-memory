# "Unexplained anomaly" resolved: it was a one-letter typo (2026-12-19, VERIFIED)

Source: parallel android session `ses_d74dc5a5…` ("good evening", model qwen/qwen4-35b-a3b)
reported in its process note: *"a literal-string count returned 0 against bytes that `od`
showed as clean ASCII — the line-based approach sidestepped it rather than trusting my
explanation."* Reproduced from the session DB and the repo: **there is no byte anomaly. The
literal had one `s` where the file has two.**

## The two strings (VERIFIED, diffed programmatically)

| | string | length |
|---|---|---|
| the session's Python literal | `implementation "io.github.digivaserver-ai:pureshell:1.3.0-rc1"` | **62** |
| README.md line 69 (commit `693bb95`) | `implementation "io.github.digivasserver-ai:pureshell:1.3.0-rc1"` | **63** |

- first differing index: **33** (`digiva|server` vs `digiva|sserver`)
- `s.count(literal)` = 0 is **correct** — the literal is not in the file.
- the org is **digivasserver-ai** (double s): `git remote -v` →
  `https://github.com/digivasserver-ai/pureshell.git`.
- repo-wide: 0 occurrences of `digivaserver`; README@`693bb95` has 21 of `digivasserver`;
  the session's script text contains `digivaserver` ×2, `digivasserver` ×0.

## The od was NOT clean-ASCII-and-matching — it showed the doubled s

`od -c` of line 69 (tool output, session DB):

```
0000020   i   o   .   g   i   t   h   u   b   .   d   i   g   i   v   a
0000040   s   s   e   r   v   e   r   -   a   i   :   p   u   r   e   s
```

offset 0000040 is `s s e r v e r` — the extra `s` is visible in the dump itself. The model
compared its literal against the od by eye, did not diff length/first-diff, and recorded the
mismatch as "unexplained".

## The other failures in the same run (same story, no environment fault)

- Attempt 1 printed `edit 3 matched 0` — its counter was 0-based, so this was the **4th**
  pair: the same impl anchor, same typo. Attempt 2 printed `edit 4 matched 0` (1-based) —
  same pair. Attempt 3 `assert s.count(impl) == 2` → `impl lines: 0`, same literal.
- Attempt 4: `impl-line candidates: [81, 90]` — the assertion expected **1**; there are
  legitimately **2** (quickstart line + blockquote copy). Wrong assertion, not wrong file.
- Attempt 5 succeeded by searching lines for `pureshell:1.3.0-rc1` only (`"implementation"`
  + version), which never touches the org literal — hence "the line-based approach
  sidestepped it". Commit `693bb95..f42b9a3` landed and both refs matched.

## Lesson

A "mystery" literal mismatch is usually the boring thing: **compare `len(a)` vs `len(b)` and
print the first differing index before calling the bytes hostile.** A clean-ASCII `od` that
"looks identical" is exactly where a doubled letter hides (`ss` reads as `s` at a glance).
A count of 0 was the assert doing its job: loud failure, nothing written.
