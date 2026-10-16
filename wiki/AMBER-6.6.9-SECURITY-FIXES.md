# Amber 6.6.9 — security-fix study (Android Nostr signer)

**Studied 2026-10-16, from the release URL alone**, by reading all three GHSA
advisory pages, all three fix commits (fetched as `.patch`) and the GitHub
release API in this session. Claims tagged `VERIFIED` were read in those
sources here; the lab-context section carries its own live-state tags.

Amber is the Android **Nostr signer** (`com.greenart7c3.nostrsigner`, MIT,
[greenart7c3/Amber](https://github.com/greenart7c3/Amber)) — other apps ask it
to sign instead of holding keys themselves (the advisories name NIP-46 clients).
6.6.9 (published `2026-10-14T12:42:56Z`, **two days after 6.6.8**) is a security
release: it fixes **three GHSAs**, all reported by
[@mptfire](https://github.com/mptfire), all published 2026-10-14, **no CVEs
assigned** to any of the three. Each fix commit lands with real regression tests
(concurrency race tests, an instrumented clipboard test, a Keystore rotation
test) — which is why this is worth a memory page.

## 1. The three advisories

| GHSA | Severity / weakness | Affected | Patched | Fix commit | Note |
|---|---|---|---|---|---|
| [GHSA-8f7m-9g64-vrjw](https://github.com/greenart7c3/Amber/security/advisories/GHSA-8f7m-9g64-vrjw) | **High** — CWE-367, CWE-863 | ≤ 6.6.8 | 6.6.9 | `acee824` | advisory states *"This report was submitted with AI assistance"* |
| [GHSA-g62f-m6pm-jv9p](https://github.com/greenart7c3/Amber/security/advisories/GHSA-g62f-m6pm-jv9p) | **High** — CWE-459 | ≤ 6.6.8 | 6.6.9 | `ed89f4c` | |
| [GHSA-wv7c-hq2j-ppc5](https://github.com/greenart7c3/Amber/security/advisories/GHSA-wv7c-hq2j-ppc5) | Moderate — CWE-362, CWE-703 | ≥ 6.5.0, ≤ 6.6.8 | 6.6.9 | `85d4393` | data-loss bug, no attacker involved |

Both High advisories carry a workaround section because they were live for
every release before 6.6.9.

### GHSA-8f7m — revoked/rejected permissions could keep authorizing (High)

- **Effect.** An app the user had revoked, or explicitly rejected for a request
  type, could keep getting requests signed, encrypted or decrypted without
  being asked. Already-approved operations were not retroactively cancelled.
- **Root cause A — cache race.** `CachingApplicationDao` caches permission
  lookups per account. A lookup that read the database just before a revocation
  could write its stale result into the cache *after* the revocation cleared
  it — the grant stayed live "until the cache entry was evicted or the app
  restarted". An authorized app sending requests continuously could widen the
  window. Two write paths (accept/reject dialog choices, "reset connection")
  also **bypassed the cache entirely**, so they left stale entries behind.
- **Root cause B — policy order.** When an app's sign policy was "I fully
  trust this application", an **active explicit reject rule was ignored**.
- **Fix (`acee824`, "Keep revoked permissions revoked").** Generation counters:
  every invalidation bumps `cacheGeneration` / `getAllGeneration`; a read
  records the generation when it starts and **only stores its result if the
  generation is unchanged** (otherwise the result is dropped). An active reject
  (`rejectUntil > now && acceptable == false`) is now checked **before** the
  fully-trusted `signPolicy == 2` shortcut in `IntentUtils.isRemembered`. All
  permission writes go through the caching DAO (`Amber.instance.dao(npub)`), so
  they clear stale entries.
- **Tests.** Three new `CachingApplicationDaoTest` cases use `CountDownLatch` +
  a second thread to genuinely interleave a read against a revocation/deletion
  ("modes a signing request racing a revocation from the UI"); `IntentUtilsTest`
  gained the active-rejection-vs-trust case.

### GHSA-g62f — copied secrets were not cleared from the clipboard (High)

- **Effect.** On Android 10+, the promised 60-second clear of a copied `nsec`,
  `ncryptsec` or seed words **usually did not happen**; the secret sat on the
  clipboard until the user copied something else (Android 10–12) or the system
  cleared it after ~an hour (Android 13+). Any app brought to the foreground in
  that window could read it (Android 12+ shows a clipboard-read notice;
  13+ hides sensitive previews).
- **Root cause.** The clear ran as an **in-process coroutine**, and before
  clearing it *read* the clipboard to check the secret was still there. From
  Android 10, an app without input focus reads the clipboard as empty — the
  normal state once the user switched away to paste — so the check failed and
  the clear was skipped. Process death also killed the timer.
- **Fix (`ed89f4c`, "Clear copied secrets even when Amber is in the
  background").** The clear is scheduled as an **inexact `AlarmManager` alarm**
  (`setAndAllowWhileIdle`, `ELAPSED_REALTIME_WAKEUP`) handled by a new
  `SensitiveClipboardClearReceiver` (`exported=false`), so it survives process
  death. The alarm carries a **salted SHA-256 of the secret — never the secret
  itself** (16-byte `SecureRandom` salt; compare with `MessageDigest.isEqual`).
  Clear decision: **unreadable clipboard → clear** (tradeoff: may also wipe
  something the user copied in that window while Amber was backgrounded);
  readable → clear only if the hash still matches. `WorkManager`/`JobScheduler`
  were rejected: they batch jobs of a not-running app (commit message: held the
  clear back **>10 min on a test device**; code comment estimates ~30 min). The
  inexact alarm may itself be deferred up to 75% of the delay (~45 s on top of
  the 60 s) even in Doze. The fix does **not** stop reads during the 60 s.
- **Tests.** Unit tests for the clear decision (incl. salt-dependence); an
  instrumented test that reads the clipboard **with no window open** by
  adopting the shell-only `android.permission.READ_CLIPBOARD_IN_BACKGROUND`.

### GHSA-wv7c — key rotation could permanently destroy the nsec/seed (Moderate)

- **Effect.** Changing the "require unlocked device" setting could leave the
  account's private key/seed words encrypted under a **deleted** Keystore key —
  permanently lost unless backed up, signing with that account dead.
- **Root cause.** The setting is a flag fixed on the AndroidKeyStore key at
  generation time, so toggling it replaces the wrapping key. The old code
  **deleted the old key before the secrets had been re-encrypted and written
  back**; a process death, failed key generation or failed write in that window
  lost everything. Values that failed to decrypt were silently skipped and then
  lost with the key, and values written during the rotation (e.g. a new NIP-46
  connection) were encrypted with the old key.
- **Fix (`85d4393`, "Rotate the wrapping key without risking key loss").**
  A two-alias protocol (`AMBER_AES_KEY` / `AMBER_AES_KEY_B`):
  1. New key is generated under the **free** alias; the old key is untouched.
     It must pass a probe round-trip (`KEY_CHECK_PROBE`) before being trusted.
  2. **One synchronous preferences `commit()`** makes the new alias active and
     records the policy atomically (`commit()`, not `apply()`/KTX `edit {}` —
     the code comments call this out, because KTX discards `commit()`'s
     result). Before it lands nothing changed; after it, writes use the new key
     and reads **fall back** to the old key (`AEADBadTagException` on the active
     key → retry with the previous key).
  3. A **sweep** moves every stored secret with **compare-and-set writes**
     (Room: `UPDATE … WHERE key = :key AND secret = :expected` returning the
     row count; DataStore/PIN/WebDAV equivalents; WebDAV write switched from
     `apply()` to `commit()`). Up to 3 passes (`MAX_SWEEP_PASSES`), so values
     written during the sweep are still picked up. The old key is deleted
     **only after a full pass finds nothing to move and nothing it failed to
     read**. An interrupted rotation is **resumed at app start**
     (`completePendingRotation`); if the recorded alias is missing but the
     other alias still holds a key, the survivor is **adopted** instead of
     minting a fresh key.
  4. Error taxonomy before deleting anything: only errors that *prove* the
     ciphertext belongs to a different key (GCM tag mismatch, malformed
     base64/buffer) may be treated as `Unreadable`; anything else (device
     locked under the policy, keystore/provider failure) is `Failed` and
     **keeps the old key alive**.
- **Tests.** Instrumented `KeyRotationTest` rotates both directions against the
  **real Keystore** (exactly one alias must remain); unit
  `KeyRotationMigrationTest` pins all 7 per-value decisions; envelope-crypto
  tests updated for CAS semantics.
- **Context in the code comments:** references earlier Amber advisories
  `GHSA-8844-q5vh-9j8f` (the "require unlocked device" feature this rotation
  serves) and `GHSA-5fjp-ghh8-wch8` (envelope encryption of the application
  rows the sweep rewrites) — i.e. this codebase has a visible history of
  security iteration, and 6.6.9 is one more step in it.

## 2. Release + exposure facts

| tag | published |
|---|---|
| v6.5.0 | 2026-08-14 |
| v6.6.0 | 2026-08-31 |
| v6.6.4 | 2026-09-14 |
| v6.6.5 | 2026-09-21 |
| v6.6.6 | 2026-09-28 |
| v6.6.7 | 2026-10-05 |
| v6.6.8 | 2026-10-12 |
| v6.6.9 | **2026-10-14** |

~weekly cadence; 6.6.9 is an emergency release 2 days after 6.6.8 with the
advisories published the same day as the fixes — coordinated disclosure.
Beyond the three fixes, 6.6.9 also repairs `nostrconnect://` approvals from the
multi-request screen never getting a reply, and the multi-request screen is now
grouped by app with per-app "remember my choice".

Release assets (APKs + a GPG-signed manifest; largest relevant:
`amber-arm64-v8a-v6.6.9.apk`, 21,228,829 bytes). Verification material:
`manifest-v6.6.9.txt` + `.sig`, key
`44F0AAEB77F373747E3D5444885822EED3A26A6D` (`gpg --keyserver
hkps://keys.openpgp.org --recv-keys …`), sha256 re-check against the manifest.
Amber is distributed via F-Droid, Zapstore, Obtainium and the GitHub releases
page — **the signing key differs per channel**, so an in-place update must come
from the channel the installed build came from.

## 3. Reusable patterns (the transferable part)

1. **Generation-counter cache invalidation** — instead of only invalidating on
   write, a read verifies the invalidation generation didn't move while it was
   reading. Small, lock-friendly, and kills the whole read-vs-invalidation
   race class. Directly applicable to any permission/policy cache (including
   the lab's own gates).
2. **Deny rules before trust shortcuts** — evaluate an active explicit reject
   *before* any "fully trusted" fast path. Policy-evaluation order is a
   vulnerability class of its own (CWE-863).
3. **Sensitive clipboard lifecycle** — an in-process timer is not a guarantee:
   use a system alarm (survives process death), carry a salted hash not the
   secret, and accept the documented tradeoff that an unreadable (unfocused)
   clipboard must be cleared blind. JobScheduler/WorkManager are unusable for
   short deadlines on a mostly-not-running app.
4. **Keystore rotation checklist** — never delete a key that still protects
   data: switch-first (atomic `commit()`), then sweep with CAS writes, resume
   at start, adopt a survivor alias, and classify errors (tag mismatch ≠
   keystore-unusable) before any destructive step. Includes the sub-lessons:
   `commit()` not `apply()` when the result matters; prove the new key with a
   round-trip before switching.
5. **Test techniques worth copying** — `CountDownLatch` interleaving tests for
   cache races; `adoptShellPermissionIdentity(READ_CLIPBOARD_IN_BACKGROUND)`
   to observe the clipboard from an unfocused app; instrumented rotation
   against the real Keystore, not a mock.
6. **Error-message discipline** — the fixes' commit messages state the rejected
   alternatives and the numbers behind them (`WorkManager >10 min`, `inexact
   alarm ≤75% deferral`). That is the same evidence style this lab uses.

## 4. Meta: AI-assisted on both sides

- **The project itself is AI-assisted development.** Repo root carries
  `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING-WITH-AI.md`, `.claude/`, `.codex/`,
  `.agents/` and `apkdiff.py`; the sibling Citrine repo has
  `.agents/skills/ngit`. `VERIFIED` (API listing).
- **At least one advisory was AI-assisted security reporting** — GHSA-8f7m
  states *"This report was submitted with AI assistance"*; all three share the
  same reporter. The reports are concrete (root cause, impact, patch commit,
  workarounds), which is the shape this lab's own security thread
  (`wiki/BUGBOUNTY-LAB101-ASSESSMENT.md` reuse patterns, `COMMUNITY-FOCUS.md`)
  argues AI reporting should take.

## 5. Lab context (why this is on the phone's radar)

- The phone **runs the same author's other app**: `com.greenart7c3.citrine`
  (Citrine — "a Nostr relay in your phone", MIT) `versionCode 64`, per the
  VERIFIED 2026-10-09 inventory (`wiki/android/INSTALLED-APPS-20261009/`).
- **Amber itself is NOT in that snapshot.** The live re-check on 2026-10-16 was
  **INCONCLUSIVE**: the adb wireless transport is down (connect refused to
  `192.168.1.32:38855` at 08:34, `/root/adb_endpoint.txt` empty since 08:21,
  `autoconnect` service up and cycling). Per the evidence rule, an empty probe
  is not "absent" — recheck `pm list packages` for `greenart` once the
  transport is back.
- Amber was not mentioned anywhere in the memory repo before this doc; if it is
  ever installed/updated, use the channel-appropriate APK and verify the
  manifest signature first (section 2), and prefer the arm64 asset on `r12s`.

## 6. Verification notes (reproduction)

- Release page + assets: `https://github.com/greenart7c3/Amber/releases/tag/v6.6.9`
  and `gh api repos/greenart7c3/Amber/releases/tags/v6.6.9 --jq '.assets[]'`.
- Advisory pages (three GHSAs, `github.com/greenart7c3/Amber/security/advisories/…`).
- Fix commits as patches: `https://github.com/greenart7c3/Amber/commit/<sha>.patch`
  for `acee824`, `ed89f4c`, `85d4393` (full hashes in the `.patch` headers;
  the file paths above are taken from these patches).
- Release cadence + license: `gh api repos/greenart7c3/Amber/releases` and
  `gh api repos/greenart7c3/Amber --jq .license.spdx_id` → `MIT`.
