# Corpus rebuilt with BOTH sides — assistant text was invisible, and here is why (2026-12-05)

Owner ask: *"can we rebuild corpuse with updaated data pulling all text both yous and mune".*
Built at `/root/corpus-both-sides/`, tool `/root/bin/corpus_both_sides.py`, read-only against
`opencode.db`.

## The gap this closes — and it was a schema problem, not a missing one

The earlier passes (recorded in `wiki/SESSION-CALM-COMET-20261202.md` and
`wiki/SOFTWARE-CORPUS-20261124.md`) pulled **user** text only. The reason was never written
down. It is this:

```code
session_message.type   = 'user' | 'assistant' | 'system' | 'synthetic' | 'idle' | …
data.text              = present for user / system / synthetic
data.content           = a LIST of parts, each {type, text, …} — ASSISTANT ONLY
```

**Assistant text is not in `data.text`. It is inside `data.content[]`.** So any extractor that
reads `data.text` gets 53,166 assistant messages and **0 bytes** — an empty probe that reads as
"there is no assistant text". That is F-012 again: an empty result is INCONCLUSIVE, never zero.

## What the rebuild found

| role | messages | text |
|---|---|---|
| user | 24,960 | 34.4 MB |
| **assistant** | 38,018 | **50.4 MB** |
| system | 7,646 | 34.3 MB |
| synthetic | 1,637 | 1.4 MB |
| assistant with **no** text | 15,177 | tool-only or empty |

**50.4 MB of assistant prose existed in the database and had never been extracted.** It is now
in the corpus, attributed per turn, interleaved with the user turns in `seq` order.

## The honest distribution — the promise holds for 1,055 of 15,799 sessions

```code
session files written      : 15,799
with a USER turn           : 15,799   (100 %)
with an ASSISTANT turn     :  1,055   (6.7 %)
total bytes                : 158 MB on disk (125.2 MB as a sum of file bytes)
```

**14,744 sessions contain no assistant prose at all** — they are short-lived or failed runs
where every assistant message was tool-only. The "both sides" claim is true for 1,055 sessions
and false for the rest; stating it as universal would be the same overstatement this lab keeps
correcting.

Block overhead is real and worth naming: 15,799 files at 4 KB blocks cost 158 MB against
125.2 MB of actual bytes — **33 MB (26 %) is filesystem overhead**, so `du` and `ls` disagree
and `du` is the honest one for disk.

## What is deliberately excluded

`content[].state`, `providerState`, and `reasoningEncryptedContent` — opaque, encrypted by
design, not prose. And the transport-only types (`idle`, `model-switched`, `compaction`,
`agent-switched`, `shell`, `location-switched`) carry no authored text.

## Verified by reading, not by counting

A real exchange from the largest session (`ses_e11f60ab2ffeLSE9bTWVAtWW8b`, 3,069 turns):

```code
--- USER      1794994994309 ---
hi

--- ASSISTANT 1794994994435 ---
[reasoning] The user said "hi". Let me respond in character as the dev-unlimited agent. …
Let me run a few commands in one batch to give a useful status.
```

674 user turns, 1,693 assistant turns in that one session. The interleaving is time-ordered by
`seq`, so a reader sees the conversation, not two parallel dumps.

## Evidence tags

- **VERIFIED** (2026-12-05): the schema — `data.text` vs `data.content[]` · the role histogram
  over all 109,988 `session_message` rows · 34.4 / 50.4 / 34.3 / 1.4 MB by role · 38,018
  assistant messages with text and 15,177 without · 15,799 files, 15,799 with a user turn,
  1,055 with an assistant turn · a verbatim both-sides exchange · 158 MB `du` vs 125.2 MB
  summed bytes.
- **CORRECTED (the prior record):** "session extracts" in `leba-corpus/sessions/` covered the
  user side only, and the reason was never stated. Now stated as a schema fact.
- **NOT CLAIMED:** that all 15,799 sessions have both sides. 1,055 do.
- **NOT DONE:** the corpus is not indexed or searchable — it is written as flat files. Wiring
  it into `leba-ask` / the library base is a separate task.
