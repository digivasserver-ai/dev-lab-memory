# PR-mode config cleanup — the dead things around a live agent (2026-12-12)

Owner report: *"the mode for PR manage has A corpse."* Went looking. The agent itself is not the
corpse — it loads, it is complete, and it answers. What was dead was **around** it: a duplicate
config file holding a live MCP server, 17 lines of nothing inside the `mcp` object, a commit
instruction that can no longer succeed, and 44 stale backup files sitting in the live config
directory.

## 1. First: prove the mode is alive (VERIFIED)

- Live server view — `opencode api get /api/agent` → the `pr-manager` entry is present and fully
  formed: `mode=primary`, `steps=200`, `color=#f5a97f`, `system=2956 chars`, `hidden=false`,
  `permissions` merged (global + agent), `request` empty. Its keys
  (`color, description, hidden, id, mode, name, permissions, request, steps, system`) match
  `github-gitlab`, `android` and `sales-rep` exactly.
- Schema check against the V2 agent reference: `agents.<id>` with `description`, `mode` (`primary`
  | `subagent` | `all`), `model`, `system`, `permissions` (`action`/`resource`/`effect`), `steps`,
  `hidden`, `color`, `disabled`, `request`. The entry uses only documented fields.
- End-to-end run: `opencode run --agent pr-manager "…"` → `pr-manager · deepseek-v4.1-flash-free`
  returned the asked-for string, **rc=0**. Ran again after the cleanup below: same result.

So: no zombie. Four dead things were found next to it, and all four are now fixed.

## 2. DEFECT — two config files, one holding a live MCP server

`~/.config/opencode/` contained **both** `opencode.jsonc` (77 KB, the real config) **and**
`opencode.json` (277 bytes, dated 2026-12-06) holding nothing but the `braintrust` MCP server —
with its API key inline. Both were being read and merged (`opencode mcp list` showed
`braintrust connected`, and braintrust is defined only in the `.json`).

Two problems: the sanctioned secrets home per F-015 is `.profile` + `opencode.jsonc`, so a second
file carrying a key is off-policy; and a second config file can silently shadow a later edit to
the first.

**Fix (VERIFIED):** folded the `braintrust` block into `opencode.jsonc`'s `mcp` object, then retired
the duplicate to `backups/opencode.json.bak-20261212-merged`. After the move,
`opencode mcp list` → `braintrust connected`, 13 servers connected (unchanged).

## 3. DEFECT — 17 whitespace-only lines inside the `mcp` object

The `mcp` object opened with 17 lines of four spaces before the first real key — residue of
entries deleted in earlier sessions. Harmless to a parser, but it reads as a truncated file and
cost five minutes of "is this block empty?". Removed; `json.load` still VALID and all 17 servers
still present.

## 4. DEFECT — a live agent instructing a commit route that now fails

The `pr-manager` system prompt told the agent to *"record … and commit via `/root/memory_sync.sh`"*.
That script **exits rc=1 every run** since the GitLab PAT expired (DEFECT-68,
`wiki/GITLAB-TOKEN-EXPIRED-20261212.md`) — so every activation that followed its own procedure
ended in a red failure with the work committed but the sync reported broken.

**Fix (VERIFIED live, no restart needed — OpenCode hot-reloads config):** the loop now says
*"commit via `/root/github_sync.sh --push` (GitHub is authoritative while the GitLab PAT is
expired — DEFECT-68; re-run `/root/memory_sync.sh` once it is renewed)"*. Confirmed from the
running server (`system=3081 chars`, both phrases present) and mirrored in
`wiki/PR-MANAGER-ORIENTATION.md` (loop step 4 + the surface table row).

## 5. Housekeeping — 44 backup files in the live config directory

`~/.config/opencode/` held 46 files, 44 of them `*.bak-*` copies going back to 2026-10-08. Moved
to `backups/` (non-destructive, `mv -n`), leaving `opencode.jsonc`, `cli.json`, `service.json`,
`ANDROID-SKILLS.md` and the `agents/commands/skills` dirs. Config still VALID, MCP still 13
connected, agent list unchanged (14 entries, `pr-manager` among them).

## What was NOT touched

- The agent's position, pillars, voice rules and 30-day plan — those come from the owner directive
  and are correct.
- `default_agent` remains `dev-unlimited`; `pr-manager` stays a selected mode, never the default.
- The Braintrust key was not rotated and not printed anywhere new — it moved between two files on
  the same disk, in the direction of the sanctioned home.

## Durable lesson

An agent definition can be perfect while the surface around it rots: a duplicate config file that
shadows it, dead whitespace that looks like corruption, a procedure step pointing at a script
that is known-red, and a directory so full of backups the real file is one of 46. When someone
says a mode is broken, check the **runner and its inputs** before rewriting the prompt — here the
prompt was fine and four of its inputs were not.
