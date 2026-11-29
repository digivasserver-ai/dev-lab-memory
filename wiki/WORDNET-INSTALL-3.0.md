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

## Wiring — DONE 2026-11-29, VERIFIED functional (rc=0)

Installed with owner go. Two independent traps cost real time and both are now
solved on the record:

1. **`nltk.data.path` sandbox rejects symlinks.** A symlink
   `~/nltk_data/corpora/wordnet -> /usr/share/wordnet-3.0/dict` raises
   `PermissionError: Security Violation ... Unauthorized path` because NLTK 3.10
   (`nltk/pathsec.py`, `_ALLOWED_ROOTS`: the `nltk.data.path` entries plus
   `~/nltk_data` and `/usr/share/nltk_data`) **resolves** the link and the target
   escapes the allowed root. Fix = a real copy, never a link.
2. **Two WordNet versions coexist and are NOT interchangeable.** Hash compare of
   the overlapping files (`sha256sum` first 16 hex): `adj.exc`, `adv.exc`,
   `verb.exc`, `cntlist.rev` IDENTICAL; **`data.noun`, `data.verb`, `data.adj`,
   `data.adv`, `index.*`, `index.sense`, `noun.exc` all DIFFER.** Cause is a
   version split, not corruption: the rpm `dict/` header reads
   **"WordNet 3.1 Copyright 2011"** (82,221 noun lines) even though the path and
   the package name both say `3.0`, while NLTK's package is **WordNet 3.0**
   (82,144 noun lines). The rpm also ships files NLTK does not have
   (`cntlist`, `sentidx.vrb`, `sents.vrb`, `cousin.exc` — the last is 0 bytes —
   `log.grind.3.1`, `verb.Framestext`, `dbfiles`) and **lacks `lexnames`**, which
   `WordNetCorpusReader` opens unconditionally, so the rpm dict alone can never
   load in NLTK.

### Final layout (both layers kept, deliberately separate)

| layer | data | consumer | version |
|---|---|---|---|
| venv + corpus | `/root/venvs/wordnet` (nltk 3.10.4) + `/root/nltk_data/corpora/wordnet` (18 files, from `nltk.download('wordnet')`) | python code, `/root/bin/wnq` | WordNet 3.0 |
| system rpm | `/usr/share/wordnet-3.0/dict` (21 files) | `wn` / `wnb` CLI | WordNet 3.1 |

### VERIFIED functional (2026-11-29, `/root/venvs/wordnet/bin/python`)

147,306 noun lemmas · `wn.synsets('dog')` → 5 senses ·
`dog.n.01` definition + hypernyms `canine.n.02, domestic_animal.n.01` ·
`lexname()` → `noun.animal` (proves `lexnames` is read) ·
`morphy('running','v')` → `run` · antonyms of happy → `unhappy` ·
`wup_similarity(dog.n.01, cat.n.01)` = 0.8571 · `synsets('bank')` = 18.
Separately `wn bank -synsn` still returns 10 senses from the 3.1 dict — the two
layers do not interfere.

### Usage

`/root/bin/wnq <word>` (helper) or, in code:
`import nltk; nltk.data.path.append('/root/nltk_data')` then
`from nltk.corpus import wordnet as wn`.

## INCONCLUSIVE

If the owner meant a WordNet install **inside Termux's private dir** (`pip` in
Termux, not the proot), that is unreadable from here — shell uid, no root. Settle
it with `ls ~/nltk_data` inside Termux. Nothing named wordnet exists in
`pm list packages` or `/sdcard/Download`, so no Android-side install happened.