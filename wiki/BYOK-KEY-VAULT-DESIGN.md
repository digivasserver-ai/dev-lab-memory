# BYO-key vault — design (spec only, no code)

**Status: DESIGN 2026-12-06. Nothing built. Owner asked for the spec first and will decide on code after reading it.**

Companion to `wiki/INTELLIJ-PUBLISH-AND-ATTENTION-20261206.md` (the publishing/attention thread this
came out of).

---

## 0. What was asked, and what was refused

The request arrived in two halves:

1. *"a automation that gets a fresh api key after free use implementing a 1useKey"*
2. *"a gate that holds a api key and subkeys"*

**Half 2 is the design below. Half 1 is refused, and not on taste — it fails on its own terms:**

- Providers bind entitlements to **account identity**, not to a string. Cycling free tiers means
  creating accounts, and signup is gated on phone/email/card verification plus device fingerprint, so
  the automation breaks exactly where it would need to work.
- It is **quota evasion under nearly every provider ToS**, and the account that gets burned is the one
  holding the real keys — the throwaway is not the one at risk.
- It **defeats the security goal**: a farm of keys is a farm of credentials to leak, which is the
  threat a key vault exists to reduce.

The honest version of the underlying need — *"I don't want to carry everyone's usage on my one key"* —
is solved by BYO: every user's usage is their own key, on their own account, inside their own terms.

**Recorded as a decision, not an omission.** No code, no doc, no repo will implement free-tier cycling.

---

## 1. Scope

A local service that:

- accepts **one provider API key per user** (BYO — bring your own),
- **never returns that key again** after ingestion, through any endpoint,
- stores only ciphertext plus a non-invertible fingerprint,
- issues **capability tokens** so agents can call a provider without ever holding the provider key,
- supports a token with `uses_remaining = 1` — the `1useKey` primitive.

### Non-goals

- Not a general secrets manager (not Vault, not SOPS). Scope is provider API keys, nothing else.
- Not multi-tenant across a trust boundary. One host, one operator, several local agents.
- Not a network service by default. Loopback only, like every other lab service.

---

## 2. Why BYO *and* capability tokens

These are usually presented as alternatives. They are not — they answer different questions.

| question | answer |
|---|---|
| who owns the credential and the bill? | the **user** — BYO at rest |
| what does an agent hold in flight? | a **short-lived capability token**, never the provider key |

That combination is what makes the design worth writing down: we get the security property of a key
gate (agents never see the real key) **without** the abuse surface of a shared master key (nobody can
farm a pool that isn't theirs).

```
agent ──token──> vault ──provider key──> provider
                  │
                  └── decrypts in-process, only for that user's record
```

The plaintext provider key exists in exactly two places: the user's own input at ingestion, and a
decrypted buffer inside the vault for the duration of one upstream call.

---

## 3. Threat model

| # | threat | in scope | mitigation |
|---|---|---|---|
| T1 | key committed to git / left in a repo | **yes** | the vault never writes plaintext to disk; a repo leak yields nothing decryptable |
| T2 | database or backup stolen | **yes** | keys are AEAD ciphertext; the KEK is not in the database |
| T3 | logs / audit trail leak | **yes** | fingerprint-only logging, enforced by a filter and tested |
| T4 | row transplant in the DB (move Alice's blob into Bob's row) | **yes** | AAD binds ciphertext to `user‖provider‖key_id`; transplant fails authentication |
| T5 | one agent reading another's key | **yes** | no endpoint returns plaintext; tokens are scoped to one `key_id` |
| T6 | a leaked capability token replayed | **yes** | expiry + `uses_remaining`, consumed with an atomic conditional update |
| T7 | process memory / core dump | **partial** | plaintext buffers zeroed; core dumps disabled; cannot defend against an attacker who can read process memory as it runs |
| T8 | host root, or the KEK itself stolen | **no — out of scope** | stated plainly: anyone with the KEK and the DB has the keys |
| T9 | provider-side compromise | **no** | not ours |
| T10 | timing side channels in the decrypt path | **no** | not addressed; noted rather than pretended |

T8 is the limit that must be said out loud: this protects **data at rest and accidental disclosure**,
not a fully compromised host.

---

## 4. Crypto design

### 4.1 Two layers, so rotation is cheap and atomic

```
passphrase ──Argon2id(salt)──> KEK (32 B)
                                │  AES-256-GCM, AAD = v‖user‖provider‖key_id
                                ▼
                        wrapped DEK (32 B, per record)
                                │  AES-256-GCM, same AAD
                                ▼
                       provider key (ciphertext)
```

- **KEK** — derived once at start-up from a passphrase via Argon2id, or loaded as a raw 32-byte file.
- **DEK** — random 32 bytes **per record**.
- The provider key is sealed under the DEK; the DEK is sealed under the KEK.

**Why the extra layer:** rotating the KEK re-wraps DEKs only. No provider key is decrypted or
re-encrypted, so rotation is small, fast and atomic — which is the difference between a rotation
procedure that gets run and one that gets postponed forever.

### 4.2 AAD is the anti-transplant mechanism

```
aad = b"v1|" + user_id + b"|" + provider + b"|" + key_id
```

Every seal and open passes this AAD. An attacker with **write** access to the database can move
ciphertext between rows; with AAD binding, that produces an authentication failure instead of
somebody else's key. This is the single cheapest property in the design and the one most often
forgotten.

### 4.3 Record format

```json
{
  "v": 1,
  "kdf": "argon2id",
  "kdf_params": {"t": 3, "m": 65536, "p": 1, "salt": "<b64 16B>"},
  "wrap_nonce": "<b64 12B>",
  "wrapped_dek": "<b64 48B>",
  "data_nonce": "<b64 12B>",
  "ciphertext": "<b64 len(key)+16B>"
}
```

Nonces are 12 random bytes per seal and **never reused** — with random nonces the GCM birthday bound
is ~2³² messages per key, orders of magnitude above anything this vault will ever do.

### 4.4 Fingerprint

`sha256(provider_key)[:16]` in hex — shown to the user so they can tell *"which key is this?"*
without the vault ever revealing it. Non-invertible at 16 hex chars against a 256-bit key.

---

## 5. Capability tokens and the `1useKey` primitive

```
token = "dg_" + key_id + "_" + base64url(32 random bytes)
```

- The vault stores **`sha256(secret)` only** — a database dump yields no usable token.
- A token carries a policy: `uses_remaining` (nullable = unlimited), `expires_at`,
  optional `allowed_models` and a daily token cap.
- **`1useKey`** is simply `uses_remaining = 1`.

**Consumption must be atomic**, or two concurrent requests both spend the last use:

```sql
UPDATE tokens SET uses_remaining = uses_remaining - 1
 WHERE token_id = ?
   AND (uses_remaining IS NULL OR uses_remaining > 0)
   AND (expires_at IS NULL OR expires_at > ?);
-- rowcount 0 => refuse. Decide on the rowcount, never on a prior SELECT.
```

Consumed on the **first successful upstream call**, not on attempt — so a provider outage does not
burn a single-use token.

---

## 5b. Rotation — the economics that actually justify the design

The owner's objection to the first version of this doc was correct: it treated rotation as an
operational footnote. Rotation is the **main** value, and the arithmetic is what shows it.

### The cost of the manual swap

Swapping a key mid-build is not one edit. It is: find every consumer (repo config, CI secrets,
`.env`, service units, a running process) → update each → restart → verify → revoke the old key at
the provider. Realistically **10–20 minutes** when it goes well, **30+** when one consumer is missed
and discovered by a failing build.

### The arithmetic

| rate | rotations / year | manual @15 min | **one-click @1 min** | reduction |
|---|---|---|---|---|
| 50 APIs, 2 rotations/day **total** | 730 | 182.5 h (22.8 days) | **12.2 h** | ~15× |
| 50 APIs, 2 rotations/day **per API** | 36,500 | 9,125 h (≈4.4 work-yrs) | **608 h (76 days)** | ~15× |

At 20 minutes manual the first row becomes ~30 working days. Either reading says the same thing: once
you are past a handful of APIs, manual rotation is not a chore, it is a **job** — and at the second
rate it is more than one full-time person, for work that produces nothing.

The owner's *"minutes a year"* intuition is right about the shape, and the one-click column is how far
it actually gets: fifteen times less human time, with the remainder being machine time that costs
nothing.

### The product: a relay with a one-click rotate

The first version of this doc proposed per-provider automation adapters, and that was wrong for the
dashboard-only majority. The better shape, and the owner's:

> **a relay with a direct settings-page link, one click away from regenerating a new key**

The relay does not try to drive a provider's web UI. It does the thing that is reliable and cheap:

```
byok rotate <key_id>
   │
   ├─ prints + opens the provider's own key page   ← one click
   ├─ user regenerates there, pastes the new key    ← one paste
   └─ relay owns everything after that:
        seal → next generation → probe → promote → grace → prompt "delete the old key"
```

**Human time per rotation collapses to about a minute.** Machine time is unchanged and free. No
consumer is touched, no build is killed, and nothing about the flow depends on a provider offering a
rotation API.

#### The hard line: no dashboard credential custody

The relay stores **provider API keys**. It must never store, request or automate a provider's
*dashboard* login — that would be custody of a far worse credential class (account recovery, billing,
everything), it breaks on any 2FA, and it converts one leak into total account loss. A deep link
removes the **navigation**, not the **authorisation**. That distinction is the whole safety argument
of the one-click design, and it is not negotiable.

#### Provider registry — and the maze problem

The value of a deep link is proportional to **how deep it goes**. "Go to your provider's settings" is
not a link, it is a maze with a URL. Some providers land you straight on the key list; some need two
or three navigations from a generic settings page; some drop the destination at the login redirect.

So the registry records the **depth**, not just a URL:

```json
{
  "provider": "example",
  "settings_url": "https://provider.example/settings/api-keys",
  "link_tier": "exact",
  "survives_login": "yes",
  "rotation": "create-new-then-delete-old",
  "probe": {"method": "GET", "path": "/v1/models"},
  "link_verified_at": "2026-12-06",
  "link_last_check": {"http": 200, "final_url": "https://provider.example/login?next=/settings/api-keys"}
}
```

| `link_tier` | lands on | human effort |
|---|---|---|
| `exact` | the key list / the regenerate control | one click — the goal |
| `section` | account settings, then 1–2 more clicks | a small maze |
| `root` | the provider's homepage | worthless; record it as `root` and stop pretending |
| `broken` | 404 or a login loop | **worse than no link** |

**`survives_login` is what decides whether `exact` is real.** Many dashboards 302 to `/login?next=…`
and keep the destination (fine); others drop it and dump you at the root — that is the maze. A bot
sees the login redirect and cannot tell the two apart, so `survives_login` can only be asserted by a
**human, once per provider**, and re-asserted only when the periodic check fails.

**Verification rule:** an HTTP `200` is not proof of depth. Follow redirects, keep `final_url`, and
only call a link `exact` after a human has actually landed there. A `403`/timeout is recorded as
**INCONCLUSIVE, not broken** — a provider blocking bots is not a provider that moved its page. Link
rot is a real maintenance cost, and a dead deep link costs more credibility than a missing one, the
same rule the public site runs on: a 404 flagship is worse than no card.

#### Snapshot the clock — the rotation ledger

A rotation you cannot date is a rotation you cannot schedule. **This is the owner's second correction
to the first draft**, and it closes the same gap the deep link does, one level down: a link without a
clock tells you where the button is, not when you last pressed it. Every rotation writes a row:

```
rotation_events(key_id, generation, started_at, finished_at, duration_ms, outcome, actor)
keys.last_rotated_at, keys.rotated_count
```

Two numbers fall out, and both matter:

- **Age** — `now - last_rotated_at` per key, giving a due list. At 50 keys nobody remembers; the
  ledger *is* the memory. `byok status` should print `14 keys · 3 due · 1 overdue by 6 days`, not a
  wall of rows.
- **Duration** — how long a swap actually took. **Measured, not assumed.**

That second number **retires the weakest claim in this document**. §5b's 15-minute figure is
*derived* — a judgement. Once the relay timestamps every rotation, the annual cost stops being an
estimate and becomes arithmetic on measured data. The estimate is only standing in until the ledger
has rows.

`started_at` and `finished_at` are stored separately on purpose: the gap includes the human's
click-and-paste time, and merging it into "machine time" would hide the exact number the whole design
exists to shrink.

#### Expiry is not rotation — the clock has three hands

*"Hope I'm going to get that key on time"* is not a schedule, and it names the real failure mode: the
key is discovered dead **at the moment it is needed**. Three different things invalidate a key, they
fail differently, and they need three fields:

| what | who decides | warning | stored as |
|---|---|---|---|
| **age** | your own policy | as long as the interval | `last_rotated_at` |
| **expiry** | the provider (a date on the credential) | only if the date is exposed | `expires_at` |
| **revocation** | the provider, or you, at any moment | **none at all** | found by probe, or by a 401 |

- **Age** is the only one you control, and the only one that needs a policy rather than a fact.
- **Expiry** is a hard deadline. When the provider exposes it in the key metadata, store it and warn on
  a ladder (14 / 7 / 2 / 0 days). When it does not, record `expires_at = unknown` and use age as the
  only clock — **do not invent a deadline**, because a fabricated date is the same error as a
  fabricated measurement.
- **Revocation** arrives with no notice. The only defence is noticing it before a build does.

**Probes must not be the only detector, and must not cost quota.** A successful proxy call is a free
liveness signal: stamp `last_used_at`, and probe only a key that has been **idle** for N days or is
already `due`. Keys in active use stay verified at roughly zero token cost; an unused key still gets
checked before it matters. That is the difference between a schedule and a hope.

#### Flags — stale is a computed verdict, not a column

A due list behind `?due=1` is only read by someone who already remembered to ask, which is the same
failure as the calendar reminder it replaces. So staleness is **computed on every read** and **pushed to
the three places that act on it**:

| flag | when | what it means | correct action |
|---|---|---|---|
| `AGE` | `now - last_rotated_at > policy` | outlived its rotation interval | rotate |
| `EXPIRING` / `EXPIRED` | `expires_at` inside the ladder / past | provider-declared death | rotate now; `EXPIRED` fails closed |
| `PROBE_FAILED` | last probe got 401/403 | probably revoked already | verify, then rotate |
| `UNUSED` | no `last_used_at` for 90 d | installed, never exercised | **delete**, not rotate |

Surfaced in three places, because each is read at a different moment:

```
byok status      14 keys · 3 due · 1 overdue by 6 days · 2 flagged stale · 1 unused
GET /v1/keys     "flags": [{"code":"AGE","since":"2026-11-02","detail":"41d > 30d"}]
proxy response   X-Vault-Key-Status: stale age=41d      ← the consumer learns without a dashboard
```

That response header is the part that makes the flag real: the agent calling the proxy sees the key is
stale at the moment it uses it, with no dashboard, no report and no memory of a past conversation.

**Flags never block a working key.** A stale key is a risk, not an outage. Failing a build because a
rotation is overdue is the wrong trade and would teach everyone to disable the check. `EXPIRED` and
revoked fail closed — that is I6, and it is a different thing.

**Computed, never stored.** A `stale` boolean in a column goes stale itself the moment the policy or
the clock changes — the same defect class as a cached `dumpsys` reading. Exactly one thing is stored:
`flag_acknowledged_at`, so "I know, and I am choosing to keep it" is a recorded decision the next
person can see, rather than a permanent nag everyone learns to ignore.

**`UNUSED` is the flag I would expect to catch the real case.** A key nobody has called in 90 days is
pure attack surface: it cannot be noticed by breaking, it never appears in a failure, and it does not
need rotating — it needs deleting. Rotation hygiene misses it entirely.

### Why the proxy is what turns O(rotations × consumers) into O(rotations)

- **Keys held by consumers:** every rotation touches every consumer. Cost scales with how many places
  forgot to be updated.
- **Keys held by the vault, consumers holding tokens:** a rotation is a row write. Nothing else
  changes, because nothing else ever had the key.

This is the same reason the capability-token layer is not optional decoration: it is what makes the
rotation cost collapse. Storing keys without mediating the swap solves the easy half.

### Rotating during a live build

A dual-validity window makes rotation invisible to work in flight:

```
ACTIVE ──issue next──> ROTATING (both valid) ──probe OK──> VERIFIED ──grace──> old REVOKED
                            │
                            └──probe FAILS──> ROLLBACK to ACTIVE, old key untouched
```

The new key is deployed and **verified before the old one is revoked**, so a 40-minute build keeps
running while the vault swaps underneath it. The failure mode is "rotation did not happen", never
"everything is down".

### Two rotations, not one — do not conflate them

| | **KEK rotation** (§4.1) | **credential rotation** (this section) |
|---|---|---|
| what changes | the master key sealing the vault | the provider API key a user supplied |
| who triggers it | the operator, on compromise or schedule | the provider, the user, or a policy |
| cost | re-wrap DEKs, one transaction | update one vault row + probe + grace window |
| touches consumers? | never | never, **because of the proxy** |

---

## 5c. The Tamagotchi surface — engagement without custody

The owner's framing: a Tamagotchi you keep as an adult, where you save the URL and the key, and it
holds them and does the tracking — lists the keys and the companies using them, counts the time,
notifies you with the name and the URL to go refresh, then you paste it back. *"But it must be
secure."*

**The metaphor is not a gimmick, because the weakest link in this design is a due list nobody reads.**
A pet is a due list that notices *you*. What made Tamagotchi work was never cuteness — it was
**decay with a visible consequence, on a clock you do not control**. That is precisely the shape of
key staleness.

| the pet | the vault fact | what you do |
|---|---|---|
| hungry | `now - last_rotated_at > policy` | rotate — feed it |
| sick | `expires_at` inside the 14/7/2-day ladder | rotate **now** |
| dead | revoked, or the probe 401s | delete and reissue — bury it |
| a ghost that will not leave | `UNUSED` for 90 days | **delete**, not rotate |
| a streak | rotations completed on schedule | the only thing worth scoring |
| "I know, I'm keeping it" | `flag_acknowledged_at` | a recorded choice, not a nag |

### The six rules that make it secure (this is why it is a section, not a mockup)

1. **The pet never holds the key.** It is a client of the vault over the loopback API. Its state is
   `key_id, provider, label, timestamps, flags` — never a secret, never a prefix, never a hash. There
   is no pet database; the pet renders from the same read as `byok status`, so it cannot drift from
   the truth.

2. **The paste goes straight into the vault.** One write-only field that POSTs and is cleared on
   submit. It must never be rendered back, logged, stored in the widget's saved state, or left in
   clipboard history. This is where a friendly UI becomes a leak, and it is one line of code to get
   right and one year to regret getting wrong.

3. **Notifications carry provider, action, age and URL — and nothing else.** Not the key, not four
   characters of it, not the fingerprint. Reason, measured on this device: private notifications are
   visible on the lock screen while the device is unsecured (lab-verified 2026-12-02), so whatever a
   notification contains is effectively public to anyone holding the phone.

4. **The pet cannot unlock the vault.** No tap-to-reveal, no "feed me the key", no gesture that
   authenticates. Rotation is authorised by the vault, never by the toy.

5. **Decay rewards rotation, never survival.** A pet that thrives on longevity teaches the exact
   inverse of this design: it would reward *keeping a key longer*. "Days alive" is banned;
   "rotations on schedule" is the only streak, because that is the behaviour being bought.

6. **Silencing costs something honest.** Acknowledging a stale key records `flag_acknowledged_at`, the
   pet visibly recovers, and the flag returns at the next interval. No infinite nag — and no free
   silence either.

#### Why the Office paperclip is the cautionary tale, not the mascot

**RECORDED (general knowledge, not probed here):** the Office Assistant shipped with Office 97, was off
by default by Office XP, and was gone from the product line by Office 2007. The lesson is not
"cuteness is bad" — it is *why* a ten-year-old character got deleted:

| what Clippy did | why it failed | the rule that follows |
|---|---|---|
| fired on keyword heuristics | it was wrong often, and every wrong firing spent trust | the pet fires only on a **computed verdict from stored timestamps** — `41d > 30d` — never on a guess about what the user is doing |
| could not be silenced without being killed | so everyone killed it and lost the feature entirely | **surface and mechanism are separate decisions**: disabling the pet must leave `byok status`, `flags[]` and `X-Vault-Key-Status` untouched (**I17**) |
| could not say why it had appeared | "why is this here?" had no answer | a prompt that cannot state its cause **with the numbers** must not speak |
| spoke as an assistant | a character invites trust that a program has not earned | the pet never states a security verdict — "this key is fine" can only come from a successful probe |

The fourth is the security-relevant one, and it is not an aesthetic objection: **a personality makes an
unverified claim look verified.** That is the shape of phishing, and it is why rules 3 and 4 exist — the
toy may create the errand, but it may never confirm the outcome. A user who trusts a smiling key because
the smiling key said so has been trained to trust the wrong source, and that training transfers to the
next smiling thing they meet.

A fifth inheritance is worth naming: Clippy **lived inside the document**, holding state where the work
was. That is the custody smell rule 1 exists to prevent — the pet renders from the vault's read and
keeps no memory of its own.

**The honest cost of doing this right:** a pet that only speaks when the clock says so will be silent
for weeks at a time, and that silence is correct. Engagement is a *means* here. The day the pet is tuned
to speak more often than the flags justify, it has become Clippy with a better face.

### Where it runs, cheapest first

- **Phase 1 — `byok pet`, an ASCII/TUI in the proot.** Zero new attack surface: no app, no permission,
  no network service, no spend. It is also the only version that can be *tested* here, which is the
  reason to build it first.
- **Phase 2 — an Android widget, as a separate custody decision.** There is one genuine security
  upgrade available there: an app can use Android Keystore / StrongBox, which this proot cannot reach
  (the phone's StrongBox is off-host on `eSE1`). But that moves custody of the KEK *into an app* — a
  different design with a different threat model, not a skin over this one. Do not let a pet-shaped
  mockup smuggle that decision in.

### Honest limits

- **Gamification can train the wrong reflex.** The cheapest interaction is *dismiss*, and a pet that
  can be silenced teaches silencing. Rule 6 is the guard; it is not a proof.
- **A pet that lies is worse than a list.** If the clock is wrong or a flag is unreadable, it must say
  `INCONCLUSIVE`, not look healthy — the same rule as every other probe in this lab.
- **Engagement is not a security property.** If the pet raises the rotation count, that is a means.
  Nobody should ever be able to point at the pet as evidence the keys are safe.

---

## 6. API surface

Loopback only. **No endpoint returns plaintext key material — this is invariant I1, tested.**

| method | path | behaviour |
|---|---|---|
| `POST` | `/v1/keys` | `{provider, key, label}` → `{key_id, fingerprint}`. Write-once; the key is accepted and never echoed. |
| `GET` | `/v1/keys` | metadata only: `key_id, provider, label, fingerprint, created_at, last_used_at, last_rotated_at, rotated_count, expires_at, flags[]`. `?due=1` filters to keys past their rotation interval. |
| `DELETE` | `/v1/keys/{key_id}` | mark revoked, delete ciphertext and wrapped DEK |
| `POST` | `/v1/tokens` | issue a token for a `key_id` with a policy → the token string, **shown once** |
| `DELETE` | `/v1/tokens/{token_id}` | revoke |
| `POST` | `/v1/proxy/{provider}/{path}` | bearer token → decrypt in-process → forward → return the provider's response, plus `X-Vault-Key-Status` so the caller sees a stale key at the moment of use |
| `POST` | `/v1/keys/{key_id}/rotate` | opens a `rotation_events` row, returns `{settings_url, link_tier, next_generation}`; the new key is pasted into `PUT /v1/keys/{key_id}` and promoted only after the probe passes |
| `GET` | `/v1/keys/{key_id}/rotations` | the ledger: every attempt with `started_at`, `finished_at`, `duration_ms`, `outcome` |
| `GET` | `/v1/keys/{key_id}/consumers` | which consumers hold tokens for this key — the "who uses it" list, from `tokens.consumer` |
| `GET` | `/v1/providers` | the §5b registry: `settings_url`, `link_tier`, `survives_login`, `link_verified_at`, `link_final_url` |
| `GET` | `/v1/health` | process up, KEK loaded, DB reachable. Never reveals key state. |

The proxy is the point: the agent talks to the vault, the vault talks to the provider, and the
provider key never crosses the boundary.

---

## 7. Storage

SQLite, like the rest of the lab.

```sql
CREATE TABLE keys (
  key_id       TEXT PRIMARY KEY,
  user_id      TEXT NOT NULL,
  provider     TEXT NOT NULL,
  label        TEXT,
  fingerprint  TEXT NOT NULL,
  record_json  TEXT NOT NULL,   -- the §4.3 envelope; ciphertext only
  generation   INTEGER NOT NULL DEFAULT 1,
  status       TEXT NOT NULL DEFAULT 'active',  -- active | next | superseded | revoked
  created_at   TEXT NOT NULL,
  last_used_at TEXT,
  last_rotated_at TEXT,
  rotated_count INTEGER NOT NULL DEFAULT 0,
  expires_at   TEXT,              -- provider-declared; NULL = unknown, never guessed
  flag_acknowledged_at TEXT,      -- "I know it is stale, keeping it" - a recorded decision
  revoked_at   TEXT
);

CREATE TABLE providers (
  provider         TEXT PRIMARY KEY,
  settings_url     TEXT NOT NULL,
  link_tier        TEXT NOT NULL,  -- exact | section | root | broken
  survives_login   TEXT,           -- yes | no | unknown (human-asserted, not bot-guessed)
  rotation         TEXT NOT NULL,  -- api | create-only | dashboard | none
  link_verified_at TEXT,
  link_status      TEXT,           -- 200 | 403 | timeout | INCONCLUSIVE
  link_final_url   TEXT            -- where redirects actually landed
);

CREATE TABLE rotation_events (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  key_id       TEXT NOT NULL REFERENCES keys(key_id),
  generation   INTEGER NOT NULL,
  started_at   TEXT NOT NULL,      -- when the user asked to rotate
  finished_at  TEXT,               -- when the new key was promoted (NULL = abandoned)
  duration_ms  INTEGER,            -- includes human click+paste time, on purpose
  outcome      TEXT NOT NULL,      -- promoted | rollback | abandoned | probe_failed
  actor        TEXT
);

CREATE TABLE tokens (
  token_id       TEXT PRIMARY KEY,
  key_id         TEXT NOT NULL REFERENCES keys(key_id),
  secret_hash    BLOB NOT NULL,      -- sha256(secret), never the secret
  consumer       TEXT,               -- "which company/process uses it": lab-build, scraper
  uses_remaining INTEGER,            -- NULL = unlimited, 1 = 1useKey
  expires_at     TEXT,
  allowed_models TEXT,
  created_at     TEXT NOT NULL
);

CREATE TABLE audit (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  ts TEXT NOT NULL, user_id TEXT, key_id TEXT, token_id TEXT,
  action TEXT NOT NULL, result TEXT NOT NULL, fingerprint TEXT
);
```

**There is no plaintext column anywhere, by construction** — not "we remember not to". A test asserts
the schema contains no column that ever holds key material.

---

## 8. Invariants worth testing (these are the product)

| id | invariant | how it is tested |
|---|---|---|
| **I1** | no response body contains key material | ingest a random key, exercise every endpoint, assert the bytes never appear |
| **I2** | no log/audit line contains key material | same, scanned across the audit table and stdout |
| **I3** | a transplanted ciphertext fails to open | move row A's blob to row B → decrypt raises |
| **I4** | the database alone is useless | open with the DB and no KEK → refuse, not a null key |
| **I5** | fingerprint is stable and non-invertible | same key twice → same fingerprint; 16 hex chars |
| **I6** | a revoked key cannot decrypt | revoke, then call → refused |
| **I7** | failure is closed | missing/empty KEK → the process refuses to start |
| **I8** | plaintext does not linger | buffer zeroed after use; core dumps disabled |
| **I9** | `1useKey` cannot double-spend | N concurrent requests on one single-use token → exactly 1 succeeds |
| **I10** | a rotation never breaks an in-flight call | start a slow proxy call, rotate underneath it → the call completes on the old generation |
| **I11** | no dashboard credential is ever stored | schema inspection: no column holds anything but `settings_url` and API-key ciphertext |
| **I12** | every rotation attempt is dated | a probe-failed or abandoned rotate still leaves exactly one `rotation_events` row; `duration_ms` recomputes from `started_at`/`finished_at` rather than being trusted |
| **I13** | a link is never promoted on a bot check alone | `PUT /v1/providers` with `link_tier=exact` and no human assertion → refused; a 200 whose `link_final_url` drops to the login page cannot leave `section` |
| **I14** | expiry is never confused with rotation | a provider-declared `expires_at` in the past marks the key expired **without** a `rotation_events` row; an unknown expiry stays NULL and is never guessed |
| **I15** | a flag cannot vanish without an action | age a key past policy → `AGE` appears on every read; it clears only on rotation/deletion or a recorded `flag_acknowledged_at`, and returns at the next interval if still stale |
| **I16** | no surface leaks a key fragment | notification payloads, the pet's disk footprint (**which must be empty** — the test fails if it writes a state file at all), the audit table and every response body are grepped for the key and for any 4-character substring of it |
| **I17** | the delivery surface can be switched off without switching off the mechanism | disable the pet → `byok status`, `flags[]` and `X-Vault-Key-Status` still report every flag; re-enable it → it renders the same state, having persisted nothing |

I1 and I9 are the two that a reviewer will actually try to break. If the tests do not exist, the
security claim does not exist.

---

## 9. Crypto recipe, measured on this host (not assumed)

Everything below was **exercised on this proot on 2026-12-06**, because a design that names a library
the host cannot run is fiction.

| primitive | result |
|---|---|
| `cryptography` (wheel) | **VERIFIED** — 51.0.1 installs from a wheel in **1.86 s**, no compilation; `AESGCM` importable |
| `argon2-cffi` (wheel) | **VERIFIED** — 25.1.0 in **204 ms**; Argon2id (64 MiB, t=3) = **0.23 s** |
| `hashlib.scrypt` (stdlib) | **VERIFIED with a trap** — n=2¹⁵,r=8 **fails** `memory limit exceeded`; needs `maxmem ≥ 128·n·r = 33,554,432`; then 0.11 s |
| `hashlib.pbkdf2_hmac` (stdlib) | **VERIFIED** — 600k iterations = 0.16 s |
| C/libcrypto fallback | **VERIFIED** — `gcc` links `-lcrypto`, AES-256-GCM encrypts; `libcrypto.so.3.5.3` + `evp.h` present |
| CSPRNG | **VERIFIED** — `/dev/urandom`, `os.urandom(32)` |
| `openssl enc` for AEAD | **REFUTED** — `enc: AEAD ciphers not supported`. The CLI cannot do GCM; only the EVP API can |

**Recommendation:** `cryptography` 51.x in a dedicated venv (`/root/venvs/byok`) as the primary;
the C/EVP helper as the documented fallback if wheels ever become unavailable.

**Two rules that follow from the measurements:**

1. **Never pass key material in argv or env.** `/proc/<pid>/cmdline` is world-readable here, so
   `openssl`/`gpg` invocations carrying a key leak it — to the exact audience the vault is defending
   against.
2. **Never shell out per operation.** Signal-36 exposure is spawn *count*, and a subprocess per
   request also puts the key through a pipe that outlives the call.

---

## 10. Operations

- **KEK storage.** Outside the database, outside the repo. In this proot `chmod` is **not reliably
  enforced** (recorded lab fact), so the KEK's protection has to come from *location and separation*,
  not mode bits — a claim that holds is "the KEK is not in the DB and not in git", not "the KEK is
  0600".
- **Backup.** The DB backup is safe to copy anywhere; that is the point. The KEK backup must never
  sit beside it, or the separation is theatre.
- **Rotation — two different procedures, see §5b.** *KEK*: re-wrap DEKs in one transaction, retire
  the old KEK at commit. *Provider credential*: issue → probe → promote → grace → revoke, with the
  old key valid throughout so nothing breaks mid-flight.
- **Start-up.** Missing KEK → refuse to start (I7). A vault that boots with a null key is worse than
  a vault that is down.

---

## 11. Honest limits

- **Host compromise wins.** The KEK is on the host. T8 is out of scope and saying so is part of the
  design.
- **No hardware root of trust is reachable from here.** The phone's StrongBox lives off-host on
  `eSE1`, and the proot cannot reach Android Keystore (`/data/misc/keystore` is absent — VERIFIED).
  A design claiming HSM backing on this host would be lying.
- **`chmod` is not enforced in this proot** — see above; separation substitutes for permissions.
- **Timing side channels are not addressed.**
- **A `link_tier` is a human claim carrying a date, not a live fact.** A bot can only see HTTP status
  and the final URL, so a provider redesign can demote `exact` to `section` and nothing will notice
  until a rotation takes longer than it used to. The periodic check catches a dead link; only a human
  notices a maze. That is why `link_verified_at` is stored rather than assumed.
- **The ledger dates attempts, not intentions.** An abandoned rotate still needs a sweep to close its
  row, otherwise `duration_ms` stays NULL and "3 overdue" quietly counts keys nobody tried to rotate.
- **Scope is provider API keys.** It is not a general-purpose secrets manager and should not grow
  into one by accident.

---

## 12. Build plan, if it is approved

| gate | work | passes when |
|---|---|---|
| **G0** | choose the primitive | done — §9, measured |
| **G1** | `seal`/`open` + the §4.3 envelope | round-trip; I3 and I4 fail closed |
| **G2** | the 17 invariants as tests | all 17 green, especially I1, I9 and I17 |
| **G3** | proxy path against a mock provider | key never leaves the process; audit is fingerprint-only |
| **G4** | rotation state machine + ledger + **one** verified deep link | a batched verify-then-revoke that swaps a credential without touching a consumer and without killing a running build; and one provider whose `settings_url` a **human** has landed on with `link_tier=exact` |
| **G5** | decide publication | only after G2 is green — a security repo that ships before its tests is a liability |

**Ordering note.** G4 proves the §5b economics on a single provider, and it is the first gate that
exercises the **human** half of the design: the deep link must actually land on the regenerate control,
and the ledger must record how long the paste took. Neither can be asserted from code, which is why the
registry's `link_tier` is written by a person and only *checked* by a machine.

Note what G4 no longer says: **no per-provider automation adapter.** The first draft of this doc had
one, and the owner's deep-link correction removed it — an adapter only works for the minority of
providers that expose a rotation API, while a verified link works for every provider that has a
settings page. Building an adapter first would have optimised the case that was already easy.

**The pet has no gate, deliberately.** §5c describes a *surface*, not a security property: delete it and
nothing in §1–§8 changes, because the flags, the ledger and the proxy are what do the work. So it is not
scheduled — and I16/I17 are written to hold **in its absence**: I17 is trivially true with no surface to
disable, and I16's disk-footprint clause asserts emptiness. The moment a pet exists they stop being
vacuous, which is why they are written before it does.

Publishing is an explicit gate, not a default: the whole value of this piece is that the claims are
tested, and a half-tested security repo costs more credibility than no repo.

---

## 13. Open questions for the owner

1. **Who are the users?** Just your own agents, or a small set of people? That decides whether
   `user_id` is really a tenant or just a label.
2. **Which providers first?** The proxy shape is provider-specific, and G4 needs one whose settings page
   you can land on and describe — the deep link is the half of the design no bot can prove, so the first
   provider is a human decision rather than a technical one.
3. **Which of your 50 APIs actually support programmatic rotation?** §5b is honest about the residual:
   even at one minute per rotation, the per-API rate still costs **608 h (76 days) a year**. Programmatic
   rotation is the only thing that removes that remainder, and it exists for a minority of providers — so
   this survey decides whether the residual is permanent or merely what is left before the automatable
   ones are automated. It does **not** gate G4: the deep link does, because it works for every provider
   that has a settings page.
4. **Which key pages land `exact`?** For each provider: does the deep link reach the key list, and does
   the login redirect carry the destination through? That is one human click per provider, once — and
   it is the difference between a one-click rotation and a one-click-plus-maze.
5. **What is the age policy, and what lead time on an expiry warning** — how old may a key get before
   `AGE` fires (30/90/365 days, or only on suspicion), and how many days before a declared `expires_at`
   should `EXPIRING` start? `?due=1` survives as a filter, but the flag is what gets *pushed*, so these
   two numbers decide how often the vault speaks. The ledger can measure age from day one; it cannot
   invent either threshold.
6. **What is your real rotation rate** — 2/day total, or 2/day per API? It is the difference between
   ~23 days of work a year and ~4.4 full-time people.
7. **Publish under `digivasserver-ai` when G2 is green?**
8. **Is the pet in scope at all?** Deferring it costs adoption, not security — it is the only component
   that adds attack surface without adding a property. If the answer is "not yet", the design is
   complete without it and I16/I17 stay true by absence.

The capability-token layer is no longer an open question: §5b makes it load-bearing, because a proxy
is what reduces rotation from O(consumers) to O(1).

---

## Evidence

- **VERIFIED (this host, 2026-12-06):** `cryptography` 51.0.1 wheel 1.86 s + `AESGCM`;
  `argon2-cffi` 25.1.0 wheel 204 ms, Argon2id 64 MiB ×3 = 0.23 s; `hashlib.scrypt` n=2¹⁵ fails
  without `maxmem` (33,554,432 B needed) and succeeds with it at 0.11 s; `pbkdf2` 600k = 0.16 s;
  `gcc -lcrypto` builds and runs AES-256-GCM; `libcrypto.so.3.5.3` + `evp.h` present;
  `openssl enc` refuses AEAD; `/dev/urandom`; `/data/misc/keystore` absent.
- **VERIFIED (sweep):** no existing `1useKey` / one-time-key implementation on this storage — the only
  hits under `/root` were two Twisted test files inside the Scrapy venv. This is a fresh design, not
  a recovery of something already written.
- **DERIVED, not measured:** the §5b rotation arithmetic. It rests on an assumed **10–20 minutes per
  manual swap**, which is a judgement, not a timing I took. The *shape* (cost scales with rotations ×
  consumers; the proxy removes the consumer factor) is structural; the absolute hours are an estimate
  and should be re-derived once a real rate is measured.
- **RECORDED:** `chmod` non-enforcement in this proot (from `CREDENTIALS.md`).
- **UNVERIFIED:** how many of the owner's providers expose a rotation API (§5b's table is a shape, not
  a survey); provider ToS wording for free-tier cycling (the refusal stands on identity-binding and
  leak-surface grounds regardless); whether any of this composes into something the owner wants to run.
- **NOT BUILT:** no code, no repo, no service. This file is the whole deliverable.
