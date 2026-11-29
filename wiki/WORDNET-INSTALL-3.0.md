# WordNet 3.0 in the proot — installed, functional, unconsumed

**VERIFIED 2026-11-29 (android mode, read-only probes).**
Answers the owner question "I installed wordnet, is it effective?" — a Linux-layer
install in the Termux/proot, **not** an Android app.

## Evidence

| claim | command | result |
|---|---|---|
| installed tonight, in the proot | `rpm -q --qf '%{NAME} %{VERSION} installed %{INSTALLTIME:date}' wordnet` | `wordnet 3.0 installed Sun 29 Nov 2026 10:18:24 PM UTC`, pkg `wordnet-3.0-35.11.aarch64` |
| database complete | `ls /usr/share/wordnet-3.0/dict`; `grep -c '' dict/data.noun` | 52 MB; data.noun 82,221 lines; index.noun / index.sense / index.verb / *.exc all present |
| lookup works (not just files) | `wn dog -synsn` | 7 senses, real synonyms + hypernyms (Sense 1: dog, domestic dog, Canis familiaris => canine, canid) |
| CLIs shipped | `ls /usr/bin \| grep -E '^wn'` | `wn`, `wnb` |
| no python binding | `pip list \| grep -iE 'nltk\|wordnet'`; `import nltk` in both interpreters | empty / `ModuleNotFoundError: No module named 'nltk'` |
| no consumer in the lab | `grep -ril wordnet /root --include='*.py' --include='*.sh' --include='*.md' --include='*.jsonc'` (excl. artifacts/library); `rpm -q --whatrequires wordnet` | only llama.cpp's own upstream `llama-eval` example files (an eval-dataset mention, not this install); rpm requires-list empty |
| not on the phone | `adb shell pm list packages \| grep -ci wordnet` | **0** |

## The claim being made

**Installed and functional, but inert.** It answers `wn <word>` correctly today and
is wired to nothing. `ABSENT` consumers, not `ABSENT` capability: the database is
there and correct, the lab simply has no code path that reads it.

## What would make it effective

1. `pip install nltk` (a state change — goes through `/root/devscope/devscope.py`).
2. Point NLTK at the data: NLTK expects `nltk_data/corpora/wordnet/...`, it does
   **not** read `/usr/share/wordnet-3.0` — symlink or copy, then one
   `nltk.data.path.append(...)` line.
3. Trap: a plain `wn` run needs argv syntax (`wn dog -synsn`), not the
   `wn -over` style used for grep options — two different option grammars, both
   give confusing "invalid search word/option" errors.

## INCONCLUSIVE

If the owner meant a WordNet install **inside Termux's private dir** (`pip` in
Termux, not the proot), that is unreadable from here — shell uid, no root. Settle
it with `ls ~/nltk_data` inside Termux. Nothing named wordnet exists in
`pm list packages` or `/sdcard/Download`, so no Android-side install happened.