# broker — local capability grants for agents

**Built 2026-11-10. Core + approval flow + Google PKCE auth CLI + Gmail/Drive read
connector, 66 tests passing. No live Google call yet (no OAuth client on the box).** Code lives at `/root/broker/` (not yet a public repo).

## What it does

An agent asks for a capability (`gmail:read:1h`), the owner approves it explicitly in a
browser, and gets a single-use opaque token. Grants have absolute expiry, are stored
hashed, and can be revoked. Every request/grant/denial is appended to a hash-chained
audit log.

## Why this shape

The connector market is crowded (Composio, Pipedream, Arcade, MCP servers themselves).
The gap is **per-agent consent with expiry and revocation** — today each tool pastes its
own OAuth client and token into config, with no way to see who holds what. `devscope.py`
already proved the deny-first pattern for device actions; the broker applies the same
discipline to third-party account capabilities.

## Design decisions worth remembering

- Opaque 256-bit token + server-side lookup, **not JWT** — revocation is a first-class
  requirement and a stateless token cannot be revoked without a blocklist you already
  have. Only `sha256(token)` is stored.
- TTL is absolute UTC epoch, checked before any network call and after any refresh.
- Approval token travels in the URL **fragment**, so it never reaches the request path or
  a `Referer` header. Single-use; pending expires in 10 minutes.
- `/approve` refuses any request with an `Origin` header — a browser page submits a
  same-origin form POST instead.
- Capability → exact OAuth scope set; a token with extra scopes is refused
  (`capabilities.scopes_exceed`), so a broad token cannot be laundered through a narrow
  grant.
- Audit is hash-chained (`prev_hash` + HMAC per line); `--verify-audit` detects edits and
  deletions.

## The correction that shaped it — WebAuthn will not work here yet

WebAuthn requires a **secure context**: `https`, `file`, `localhost`, `127.0.0.1`, or
`*.localhost`. `http://100.76.192.70:8330` is none of these, so `navigator.credentials`
does not exist and the passkey prompt cannot appear. Self-signed certs are rejected
outright by Chrome on Android. `tailscaled` is not running in this proot (VERIFIED
2026-11-10: connection refused), so a `*.ts.net` HTTPS origin via `tailscale serve` is not
available either.

So slice 1 approval is a single-use loopback token + explicit click, with
`approval_method: "loopback-token"` recorded in every grant so a passkey upgrade does not
rewrite history.

## Bugs found and fixed during the build

- `GRANT_TTL_RECORD` vs `GRANT_RECORD` typo → `NameError` on every issue (caught by tests).
- `Pending` received the clock *callable* instead of its value → `TypeError` on expiry check.
- Exceptions inside a handler dropped the connection with no response → added
  `handle_one_request` override that returns 500 and logs.
- `_load_or_create_key` ran before the state dir existed → `FileNotFoundError` on first run.
- The approval page's original `fetch(application/json)` would have triggered a CORS
  preflight the server does not answer; replaced with a form POST.
- Approve URL hardcoded `PORT` instead of the actual bound port.

## Verification (2026-11-10)

- 66/66 unittest pass (25 core + 26 auth + 15 connector over real loopback HTTP).
- End-to-end over HTTP: `/request` → approve page renders → form POST approves → grant
  stored. `approve.js` serves 200.
- `--verify-audit` returns `audit chain OK`.
- Approval token and agent token both absent from `audit.jsonl` and from `grants.jsonl`
  (only `token_hash` present).
- SIGKILL during a write loop leaves **0 partial lines**; grants reload and still resolve.

## Google sign-in (step 4, done 2026-11-10)

`auth_cli.py begin|finish|status`, stdlib-only PKCE, headless (prints the consent URL so
it can be opened on the phone). `credentials.enc` = AES-GCM over the refresh token, key
from scrypt over a typed passphrase; written atomically, mode 0600.

Refusals: `state` mismatch (checked *before* the exchange), `begin` older than 120 s,
unknown scopes (`cloud-platform` etc.), scopes wider than the requested read set, an
empty scope field, and a missing refresh token.

**Bug caught by its own tests:** the first version judged the token endpoint's reported
`scope` field rather than the credential's own. The endpoint can omit scopes the token
still holds, so a `gmail.modify` token would have been stored as if it were read-only.
Now the token's field is authoritative, the reported one ignored, and anything outside
the broker's known scope set is refused at exchange time.

**Environment facts (VERIFIED 2026-11-10):** `/root/bin/python3` (3.10 shim) has
**none** of `cryptography`, `google.auth`, `googleapiclient`, `google_auth_oauthlib`;
`/root/google-workspace-mcp-venv/bin/python` has all four. Run broker tooling with the
venv. A recursive `glob("/root/**")` stalls (>2 min) here — scan named directories.

## Connector (step 5/6, 2026-11-10)

`POST /invoke` with `Authorization: Bearer <agent token>`; ops `gmail:list`,
`gmail:get` (headers + snippet, format=metadata, never a body fetch), `drive:list`
(name/id/mime/size/mtime). Order is strict: **authorize → load credential → check
scopes → network**, so a revoked or expired grant never unlocks the passphrase or
touches Google. Limit 1–50, unknown JSON fields refused, `Origin` refused, `401` with
`WWW-Authenticate: Bearer` when the header is absent.

Audit holds `op`, grant and a 16-hex hash of the account address — never the address,
token or message content.

**Bug found in the smoke test (not by the unit tests):** an unconfigured broker answered a
wrong-capability request with `400 no credential configured`, i.e. it classified the
request before checking the token. Reordered so authorization comes first; the first fix
then raised outside the `try` and stopped auditing denials, which the suite caught.

**Scope rule is deliberate and strict:** a credential's scopes must fit inside the
capability's set, so one credential per capability (`auth_cli begin --services gmail`
for Gmail, a second consent for Drive in another state dir). A multi-service credential
is refused rather than silently used narrower than it is.

## Next

1. Owner-side: create the Google Cloud OAuth client (Desktop app type), enable Gmail +
   Drive APIs, add own address as a test user. No client JSON exists on the box as of
   2026-11-10. Then: `begin` → `finish` → `broker.py --check-credential` → one live
   `gmail:list`.
2. WebAuthn only once an HTTPS origin exists (Tailscale serve, or a user CA).
