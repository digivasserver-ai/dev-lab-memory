# API Keys Index — Dev Lab (AI Quick Reference)

**Purpose:** Single source of truth for every API key/credential used in this lab.  
**Policy:** All keys are disposable. Never commit values. `/root/.profile` is the runtime source.  
**Rule:** AI reads this index → knows where to look → sources `/root/.profile` at runtime.

---

## Runtime Source (authoritative)

```bash
source /root/.profile   # loads all keys into env
```

---

## Key Inventory

| Key | Env Var | Stored In | Used By | Notes |
|---|---|---|---|---|
| **Gmail App Password** | `GMAIL_APP_PASSWORD` | `/root/.profile` + `GMAIL.md` | `gmail imap` probe, homelab APK | 16-char App Password (not account password) |
| **Gmail User** | `GMAIL_USER` | `/root/.profile` + `GMAIL.md` | `gmail imap` probe | `Digivas.server@gmail.com` |
| **Healthchecks.io API Key** | `HC_API_KEY` | `/root/.profile` | `hc_ping.sh`, `hc_loop.sh` | `hcw_PQ1BkHfWgk0acCwxHlttMTmkp6Nw` |
| **Healthchecks Ping URL** | `HC_PING_URL` | `/root/.profile` | `hc_ping.sh` | Full ping URL with UUID |
| **LangSmith / TypeSafe AI** | `LANGSMITH_API_KEY` | `/root/.profile` + `wiki/TYPESAFE-AI.md` | TypeSafe SDK, LangSmith gateway | `lsv2_pt_...` |
| **OpenRouter** | `OPENROUTER_API_KEY` | `/root/.profile` | OpenRouter probes, model calls | `sk-or-v1-...` |
| **Mega.nz Email** | `MEGA_EMAIL` | `/root/.profile` | `mega_cli.py`, `map_mega.py` | `Digivas.server@gmail.com` |
| **Mega.nz Password** | `MEGA_PASSWORD` | `/root/.profile` | `mega_cli.py`, `map_mega.py` | **Redacted in memory** |
| **GitLab Token** | `GITLAB_TOKEN` | `/root/.profile` | `gitlab_sync.sh`, `glab` CLI | **Redacted in memory** |
| **GitHub Token** | `GITHUB_TOKEN` | `/root/.profile` | `github_sync.sh`, `gh` CLI | **Redacted in memory** |
| **HuggingFace** | `HF_TOKEN` | `/root/.profile` + `wiki/HF-INFERENCE.md` | `hf-mcp-server` MCP, `/root/hf_probe.sh` | **Redacted in memory**; fineGrained, user `Digivas7`, `canPay=false` |
| **Nutstore Password** | `NUTSTORE_PASS` | `/root/.config/opencode/opencode.jsonc` | Nutstore client (parked) | **Redacted** |
| **Generic Service Key** | `SERVICE_KEY` | `/root/.profile` | Webhook runner Bearer auth | `API-KEY-12345` (placeholder) |
| **Tailscale** | — | Device-level (not in proot) | Tailscale IP: `100.76.192.70` | Proot cannot run `tailscaled` |

---

## Homelab APK Encrypted Cache (read-only for AI)

| File | Path | Encryption | Decryptable By AI? |
|---|---|---|---|
| `api_keys.conf` | `/sdcard/Android/data/dev.digivas.homelab/files/api_keys.conf` | Android Keystore AES/GCM | **NO** — key never leaves TEE |

**AI Workaround:** Don't read the encrypted file. Query the **Webhook Runner** instead:
```bash
# Webhook runner reads .profile and returns JSON
curl -H "Authorization: Bearer $SERVICE_KEY" http://127.0.0.1:8322/trigger/script/health
curl -H "Authorization: Bearer $SERVICE_KEY" http://127.0.0.1:8322/trigger/script/endpoint
```

---

## Files That Document Keys (for AI context loading)

| File | Keys Documented |
|---|---|
| `/root/.profile` | **All runtime keys** (source this at runtime) |
| `/root/dev-lab-memory/GMAIL.md` | `GMAIL_APP_PASSWORD`, `GMAIL_USER` |
| `/root/dev-lab-memory/wiki/TYPESAFE-AI.md` | `LANGSMITH_API_KEY` |
| `/root/dev-lab-memory/wiki/HF-INFERENCE.md` | `HF_TOKEN` (redacted), MCP + Inference Providers status |
| `/root/dev-lab-memory/INTEGRATED.md` | Summary table (lines 159-161) |
| `/root/dev-lab-memory/MEMORY.md` | Credentials section (line 208) |
| `/root/dev-lab-memory/CREDENTIALS.md` | Swap/runbook procedure |

---

## AI Usage Pattern

```python
# 1. Read this index to know WHICH keys exist
# 2. At runtime, source .profile in shell commands:
#    cmd = "source /root/.profile && python3 -c 'import os; print(os.getenv(\"GMAIL_APP_PASSWORD\"))'"
# 3. Never hardcode values. Never write values to memory repo.
# 4. If a key is missing → report INCONCLUSIVE → human must add to .profile
```

---

## Secret Scan (pre-commit guard)

Both `github_sync.sh` and `gitlab_sync.sh` run a secret scan before commit.  
Patterns that abort commit: `sk-or-`, `hcw_`, `lsv2_pt_`, `ghp_`, `glpat_`, `nlzy kjqc`, `API-KEY-`, `hf_`.

**If you add a new key:** Add its prefix to the scan patterns in both sync scripts.

---

## Rotation Procedure

See `/root/dev-lab-memory/CREDENTIALS.md` — "Disposable-key swap runbook."

1. Generate new key at provider
2. Update `/root/.profile`
3. Run `memory sync` (verifies + pushes mirrors)
4. Revoke old key at provider
5. Log rotation in `audit.jsonl`

---

*Generated: 2026-10-08 | Update when keys change*