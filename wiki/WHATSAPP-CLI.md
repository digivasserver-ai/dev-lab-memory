# WHATSAPP-CLI — WhatsApp Business as an OpenCode skill

**Status: VERIFIED 2026-10-29.** The phone's WhatsApp Business account is linked
as a companion device, the CLI reads/sends natively on aarch64, and the OpenCode
skill is installed globally.

## What this is

`eddmann/whatsapp-cli` v1.0.0 (MIT) — a Go CLI built on `whatsmeow` that links
WhatsApp as a **companion device** (same mechanism as WhatsApp Web) and mirrors
chats/messages into a local SQLite DB (FTS5). It is **not** an MCP server: the
author's integration model is a *skill* plus a composable CLI, which is what is
installed here.

- binary: `/root/.local/bin/whatsapp`
- source: `/root/whatsapp-cli` (shallow clone)
- data: `/root/.config/whatsapp-cli/store/` (`session.db`, `messages.db`, media)
- skill: `/root/.config/opencode/skills/whatsapp/SKILL.md` (global, auto-discovered)

## Why the upstream installer cannot be used here

`install.sh` detects Linux/arm64 and then **falls back to the x86-64 release**:

```sh
if [ "$OS_NAME" = "linux" ] && [ "$ARCH_NAME" = "arm64" ]; then
    echo "Linux arm64 builds not available, falling back to x64"
```

Release assets are only `whatsapp-linux-x64`, `whatsapp-macos-arm64`,
`whatsapp-macos-x64`. This host is aarch64 with no qemu/binfmt, so the install
would have produced an `Exec format error`, not a working binary. Build from
source instead.

## Build (reproducible, VERIFIED)

```sh
# Go 1.27.3 (official tarball; Tumbleweed zypper here has no go compiler and a broken 'snappy' repo)
curl -fsSL https://go.dev/dl/go1.27.3.linux-arm64.tar.gz -o /tmp/go.tgz   # sha256 verified against go.dev/dl/?mode=json
tar -C /usr/local -xzf /tmp/go.tgz

export PATH=/usr/local/go/bin:$PATH
cd /root/whatsapp-cli
CGO_ENABLED=1 go build -tags sqlite_fts5 -o dist/whatsapp ./cmd/whatsapp
install -m 0755 dist/whatsapp /root/.local/bin/whatsapp
```

SQLite needs CGO + `sqlite_fts5`; `gcc` and libc headers are present in this proot.

## Local patches (not upstream)

1. **Pairing code login** — `whatsapp auth login --phone +27...`
   (`internal/cli/auth.go`, `internal/whatsapp/connection.go`).
   Reason: the primary phone cannot scan a QR displayed on its own screen. This
   calls `whatsmeow.Client.PairPhone` and prints an 8-digit code for
   *WhatsApp Business → Settings → Linked devices → Link with phone number*.
   Waits for the first `code` event before requesting it; `timeout`/`error`/closed
   channel now fails with a real message instead of "websocket not connected".
2. **Web-client version refresh** — `internal/whatsapp/version.go`.
   Reason: WhatsApp rejects a stale pinned build with
   `405 Client outdated (client version: 2.3000.1040098269)`. The patch calls
   `whatsmeow.GetLatestVersion` (scrapes web.whatsapp.com), caches the result in
   `store/wa-version` for 12 h, and honours `WA_VERSION=2.3000.NNNNNNNNNN` as an
   override. Cache observed: `2.3000.1052228158`.
3. **`serve` bridge** — `internal/cli/serve.go` (new file, not upstream).
   Reason: every CLI command opens its own websocket, so nothing can hold one
   connection and still serve reads/sends concurrently. `serve` owns the single
   companion connection and exposes `GET /health`, `GET /messages`,
   `GET /events` (SSE) and `POST /send`. Outbound sends are written back to
   `messages.db` (upstream's send path never persisted them). The bearer token
   is read from `bridge-token` next to `store/` when `--token` and
   `WA_BRIDGE_TOKEN` are both unset, so a supervisor can start it with no env.

## Linked state (VERIFIED 2026-10-29T15:59Z)

- device: **27641725210**, device id 1 (WhatsApp Business)
- DB: **182 chats / 1127 messages**, 1.8 MB total config
- `session.db` = 1.1 MB — **a full account credential**; never commit it

```sh
whatsapp auth status
whatsapp chats --limit 8 -f human
whatsapp messages <jid> --limit 4 -f human
whatsapp search 'mattress' --timeframe this_week -f human   # returns a hit (VERIFIED)
```

## Operational traps (all observed here)

1. **One connection at a time.** Every command auto-syncs by opening a websocket
   with the same device identity. A second concurrent command (e.g. `auth status`
   during the initial sync) produces `StreamReplaced`, then websocket EOF. Never
   run `sync --follow` alongside command use; let a long initial sync finish.
2. **`auth status` reports `logged_in: false` right after connecting** while
   `connected: true` and syncing normally. It is a read race on whatsmeow's
   atomic `isLoggedIn` flag, not a login failure. Judge by `device.user` plus a
   working `chats` call.
3. **Auto-sync costs a connection per command** (~4 s). Use `--no-auto-sync` for
   pure local reads.
4. **405 again later?** Delete `store/wa-version` (or set `WA_VERSION`) to force
   a refresh; the cache exists so normal commands do not hit the network.
5. **Sending is a real-world side effect.** The skill exposes `send`, `forward`,
   `react`, group join/leave. Only invoke on explicit user instruction.

## Security / ToS

- This is an **unofficial** client; WhatsApp's ToS prohibit them and business
  accounts are especially sensitive to bans. The user accepted this risk on
  2026-10-29 before linking.
- `session.db` is equivalent to a logged-in device. It lives outside the repo;
  `check_evidence.sh` would block it from a commit anyway.
- Media downloaded per chat lives under `store/media/`.

## Re-verify in one pass

```sh
whatsapp --version
whatsapp auth status | grep -E 'connected|user'
whatsapp chats --limit 3 -f human
python3 - <<'EOF'
import sqlite3
c=sqlite3.connect("file:/root/.config/whatsapp-cli/store/messages.db?mode=ro", uri=True)
print(c.execute("select count(*) from chats").fetchone()[0],
      c.execute("select count(*) from messages").fetchone()[0])
EOF
```
