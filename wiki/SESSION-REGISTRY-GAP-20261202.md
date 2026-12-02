# Session-registry gap (2026-12-02)

Owner supplied `ses_dcd042bfbffeKUCVNKKzU3XMoa` and asked what it was. It exists in
`opencode.db` (69 hits) but is **absent from both generated indexes**. Recorded as a
gap in the tooling, not a session problem. No conversation content is reproduced here.

## VERIFIED

`/root/session_registry.py refresh` reports `registered sessions: 12` and rewrites
`wiki/SESSION-REGISTRY.md`, yet the queried session is **not** among them — even though
it is in the **same project** as the registering session (`project_id
cd31f2124f23b5c0556ebda23ab6bff6bdc91712`, directory `/root`).

The session's own identity, from `session_v2`:

| field | value |
|---|---|
| id | `ses_dcd042bfbffeKUCVNKKzU3XMoa` |
| slug | `cosmic-garden` |
| title | *Python /proc process scanner* |
| agent | `build` |
| project | `cd31f2124f23b5c0556ebda23ab6bff6bdc91712` (`/root`) — same as this one |
| version | 2.3.2 |
| span | 2026-12-01 19:02Z -> 19:49Z (5 user turns, 44 messages, seq 1->318) |
| outcome | `succeeded`, idle since `time_idle 1796155209191` |
| tokens | in 234,495 / out 13,767 / reasoning 10,626 / cache-read 1,835,744 |

`/root/session_index.py --session <id>` prints it fine — the *index file* is the gap,
not the DB and not the tool's per-session path.

A relay session also exists that names it: `ses_dccfd7a9bffezeFnx6TfMbTYLP`
(slug `silent-mountain`, title `relay ses_dcd042bfbffeKUCVNKKzU3XMoa`).

## What the gap means

`SESSION-REGISTRY.md` is the "who is who" document the relay protocol depends on
(`wiki/SESSION-REGISTRY.md`, `wiki/SESSION-INDEX.md`). A session from the same project
that is missing from it is a session the relay and the role map cannot see. Whether that
is by design (role-registered sessions only) or a selection bug is **UNVERIFIED** — the
refresh command takes no session filter and reported no error.

## NOT CHECKED

- whether `session_index.py --print` (no args) also omits it, which would separate "the
  regenerated SESSION_INDEX.md is broken" from "the tool's default scope excludes it";
- the selection predicate inside `session_registry.py refresh`;
- whether the same gap covers other same-project sessions.

## How to settle it

```
python3 /root/session_index.py --print | grep -c cosmic-garden
python3 /root/session_registry.py refresh --help          # any scope filter?
grep -n "def refresh\|where\|filter" /root/session_registry.py | head -20
```

All read-only. No session was modified, resumed, or messaged.
