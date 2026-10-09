# Reference repos cloned into the lab (Android RE)

**Owner doc for the `## 3b. Reference repos` table in MASTER_MAP.md.** That table is
generated from `REF_REPOS` in `/root/master_map_probe.py`, not hand-maintained — to add
or retire a repo, edit that list and run `/root/master_map.sh` (or say "master map").

## What is cloned

| repo | path | purpose |
|---|---|---|
| Awesome-Android-Reverse-Engineering | `/root/Awesome-Android-Reverse-Engineering` | docs-only curated list of Android RE training, tools, CTFs (upstream `user1342`) |

Cloned 2026-10-08 on user request ("add to root"). Docs-only, 23 files / 541K, MIT
(James Stevenson), branch `main`, HEAD `0ade43d`. Contents: training (courses, videos,
books), static tools (MobSF, QARK, Quark, AndroBugs, Dexcalibur), dynamic (Frida,
Objection, Drozer, Burp, `binder-trace`, `jnitrace`), decompilers (JADX, Ghidra, Apktool,
radare2, JEB), malware analysis, case studies, CTFs (OWASP Uncrackable, Flare-On),
obfuscation (ProGuard/R8/DexGuard), firmware (binwalk, FirmWire).

- VERIFIED 2026-10-08 — `git -C /root/Awesome-Android-Reverse-Engineering log --oneline -1`
  → `0ade43d Update README.md`; `git status --porcelain` → empty (clean tree).
- Clone was made over **HTTPS**: this proot has no `ssh` binary and no `~/.ssh`, so the
  `git@github.com:...` form the user pasted cannot work here. Both remotes exist:
  `origin` = HTTPS (working), `ssh` = the SSH URL (present so the intent is recorded).
  VERIFIED 2026-10-08 — `ssh -T git@github.com` → `timeout: failed to run command 'ssh'`;
  `git ls-remote https://github.com/user1342/Awesome-Android-Reverse-Engineering.git HEAD`
  → `0ade43d...`.
- VERIFIED 2026-10-08 — nothing was modified locally: no local commits, tree clean, so
  `git pull origin main` stays conflict-free.

## Refresh

```bash
cd /root/Awesome-Android-Reverse-Engineering && git pull origin main
```

Regenerate the map afterwards if you want the new HEAD to show up in MASTER_MAP.md
(say "master map"). There is **no watcher** for this repo by design: it is a static
awesome-list, so it is deliberately NOT added to `loop_watchdog.sh`'s supervised set.

## Tool reality in this proot (read before promising an RE workflow)

The list is a menu of tools; this lab can only run some of them. State as of 2026-10-08,
**re-probed completely** (the first version of this table under-reported — it checked a
handful of names and missed `apksigner`/`keytool`/`d8`, which are all present):

| capability | state | evidence |
|---|---|---|
| `aapt2` (ARM-native; `dump badging`, `dump xmltree`, `dump resources`) | **present** | `/data/data/com.termux/files/usr/bin/aapt2`, `2.20-android-16.0.0_r4` |
| `apksigner verify --print-certs` | **present** | Termux; verified V3.0 signing on `/root/current.apk` |
| `keytool`, `jarsigner`, `jar`, `javap`, `java`/`javac` 17 | **present** | Termux JVM (`openjdk 17.0.20`) |
| `d8` (dexer) | **present** | Termux — note: `d8` **compiles** dex, it does not decompile |
| `zipalign` | **absent** | not in Termux bin (AGENTS.md's ARM-build notes say `zipalign` runs as Java — see `agp-9-upgrade` / `r8-analyzer` skills) |
| **`jadx` 1.5.6 (dex → java) + `apktool` 3.0.3 (smali + res)** | **installed 2026-10-08** | `/root/fetch_re_tools.sh` → `/root/tools/jadx`, `/root/tools/apktool`, wrappers `/root/bin/jadx|apktool`; pinned versions + recorded sha256, `/root/fetch_re_tools.sh --verify` rc=0. They are plain JVM jars, which is *why* they run on aarch64 |
| `radare2`, `ghidra`, `frida`, `frida-server`, `objection`, `drozer`, `dex2jar`, `smali`/`baksmali`, `dexdump`, `zipalign` | **not installed** | `command -v` empty for each |
| Python for scripting | present | `/root/bin/python3` = uv CPython 3.10 shim (no system python) |

**What that means:** as of 2026-10-08 the full offline triage works here — the only step
that used to need a download (dex → java) is now installed, so `/root/re_apk.sh` runs
end-to-end: badging → manifest tree → signer → layout → secret-shaped strings →
**decompiled java via jadx**. Install/verify with `/root/fetch_re_tools.sh [--verify]`.

## Workflow test — 2026-10-08 (VERIFIED, `/root/re_apk.sh`)

Ran the pass over the lab's own artifacts. `/root/re_apk.sh <apk>` = aapt2 badging +
`/root/axml.py` manifest tree (intent-filters grouped) + `apksigner --print-certs` +
archive layout + secret-shaped dex strings.

**`/root/current.apk` → `dev.digivas.homelab` v1.0 (1)**, debug-signed
`CN=Digivas Debug, OU=Dev, O=Digivas, L=Cape Town, C=ZA`, SHA-256 `d8850a83…c75245`,
minSdk 26 / targetSdk 36. Findings worth acting on:

1. **It declares a `CATEGORY_HOME` intent-filter** — `MAIN` + `HOME` + `DEFAULT` +
   `LAUNCHER`, i.e. the app offers itself as a **Home-screen replacement**. Cross-checked
   with an independent parser: `aapt2 dump xmltree --file AndroidManifest.xml` shows the
   same two intent-filters, so this is the manifest, not a parser artefact.
2. `QUERY_ALL_PACKAGES` (broad visibility of every installed app — Play-policy sensitive)
   and `EXPAND_STATUS_BAR` (a `signature|privileged` permission a normal app can never
   hold, so declaring it is a no-op) are both requested.
3. `resources.arsc` is **40 bytes** → no compiled resources; the UI is built in code.
4. dex strings expose `showApiKeyInput` and `storeApiKeySecurely` — an API-key UI plus a
   secure-storage path. *How* it stores is the follow-up (EncryptedSharedPreferences vs
   plain), and that needs the decompile step.
5. **No URL, IP or port anywhere in the dex** — the app is local-only; its device probes
   run through `sh`/`nc` on-device (see MEMORY.md webhook-runner section).

**`/root/unihub/unihub.apk` → `dev.digivas.unihub` v1.0**, and a genuine defect in the
lab's own artifact: **`apksigner verify` → `DOES NOT VERIFY`, "Target SDK version 35
requires a minimum of signature scheme v2"**. It carries only a v1 JAR signature
(`META-INF/UNIHUB.RSA`), so a modern Android would refuse to install it. `unihub-v2.apk`
(`CN=UniHub Debug`, V3.0) verifies fine, and `out/base.apk` / `out/aligned.apk` are
unsigned intermediates (expected). Its `HubListener` service **is** correctly guarded by
`android.permission.BIND_NOTIFICATION_LISTENER_SERVICE` — verified, no finding there.

**Cross-validation of the lab's own parser:** `/root/axml.py` and `aapt2 dump xmltree`
agree on package, permissions, both intent-filters and the service permission. One caveat
found the hard way: `axml.py` renders a boolean `true` (stored as −1) as the unsigned
decimal `4294967295`, which reads like garbage; `re_apk.sh` now translates it and notes
the translation inline.

## Gap / opportunity — CLOSED 2026-10-08 (re-verified live 2026-10-09)

- **CLOSED:** the RE toolchain **is** installed. `/root/fetch_re_tools.sh` (in the style of
  `/root/fetch_toolchain.sh` / `fetch_gradle.sh`: Termux-aarch64 compatible jars only,
  `trap '' 36`, atomic writes, pinned versions + recorded sha256) put **jadx 1.5.6** and
  **apktool 3.0.3** in `/root/tools/` with wrappers on PATH. They are plain JVM jars, which
  is *why* they run on aarch64 at all. Re-verified 2026-10-09:
  `/root/fetch_re_tools.sh --verify` rc=0 (`jadx 1.5.6`, `apktool 3.0.3`, both sha256
  match the values pinned at install).
- **CLOSED:** the dex → java/smali gap is **gone** — `/root/re_apk.sh` gained a decompile
  step (section 7), so the offline triage is end-to-end from APK to java sources.
  Still absent: **ghidra** and **frida** (frida is device-side, not a proot concern).
- The gap that *replaced* it: nothing in this doc's own summary said so until
  2026-10-09 — the two bullets above sat here stale while the table at the top of this
  section already listed the tools as installed. A one-line summary and a detail table
  inside the same page disagreed for a day. See PLAYBOOK (DEFECT entry).
- **ANSWERED 2026-10-08 by the decompile step:** `storeApiKeySecurely(key)` **stores
  nothing**. It is one `Toast` telling the user to paste the key into `/root/.profile`
  by hand (`echo 'export SERVICE_KEY="<key>"' >> /root/.profile`) — and the caller then
  shows **"API key stored securely"** regardless. So the app reports a security outcome it
  never performed (false green), and the key it echoes is the kind that lands in
  screenshots and shell history. VERIFIED by reading jadx output of `/root/current.apk`.
- **`/root/current.apk` is STALE relative to `/root/apksrc`:** the built APK declares 2
  permissions, the source manifest 5 (`INTERNET`, `READ/WRITE_EXTERNAL_STORAGE` added).
  Any APK-level finding must be re-checked after a rebuild. VERIFIED 2026-10-08
  (`aapt2 dump badging` vs `grep -c uses-permission /root/apksrc/AndroidManifest.xml`).
- **FIXED 2026-10-08 (user-approved):** the `CATEGORY_HOME` filter was **deliberate** —
  the source said "Being the home app is the point: that is what makes status visible
  without the user having to open anything", so removing it was off the table. The real
  defect was that the same activity also carried `MAIN`+`LAUNCHER` in a **second**
  filter → two launcher entries. The duplicate `LAUNCHER` category is gone, `HOME`+
  `DEFAULT` kept, with a comment explaining why `LAUNCHER` must not come back. Verified on
  the installed app: `cmd package query-activities` now returns **1** launcher activity and
  still **1** HOME candidate. Source `AndroidManifest.xml.bak-20261008-categoryhome`.
- **FIXED 2026-10-08 (user-approved):** the API key was written in **plaintext** to
  `getExternalFilesDir()/api_keys.conf`, and the app showed "API key stored securely"
  unconditionally. `storeApiKeySecurely()` now encrypts with a 256-bit AES/GCM key held in
  the **Android Keystore** (no external dependency — plain `android.security.keystore`),
  writes only `SERVICE_KEY_ENC_V1=`/`SERVICE_KEY_IV_V1=` ciphertext, never echoes the key,
  and returns `Boolean` so the caller's success toast is **conditional**. `loadApiKey()`
  decrypts. Kept working: the Gmail IMAP probe (it authenticates from env vars, not from
  the stored key — its old `SERVICE_KEY=` parse was a dead read that would have broken).
  Removed the "Secure API Key Storage" dialog that advised `echo 'export SERVICE_KEY=…' >>
  /root/.profile` — exactly where the lab's real secrets live. Verified in the jadx output
  of the rebuilt+installed APK. Source backup
  `MainActivity.kt.bak-20261008-apikey`; rebuild via `/root/build_apk.sh /root/apksrc
  /root/homelab-1.1.0.apk` (rc=0, `signature: VERIFIED`).
- Build-script wart, harmless but noisy: `build_apk.sh` has no `trap '' 36`, so
  `kotlinc`'s jansi native library load fails every run
  (`UnsatisfiedLinkError … libc.so.6`). It does not affect the build — run it as
  `bash -c 'trap "" 36; exec /root/build_apk.sh …'` to protect it.
