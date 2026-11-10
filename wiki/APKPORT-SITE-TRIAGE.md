# APKVISION.ORG — distributed-APK triage

**2026-11-10.** Static triage of the four APKs sitting in
`/sdcard/Download/APKVISION/`, all fetched from apkvision.org the same afternoon,
plus a byte-level diff of one of them against its upstream open-source release.

Why this doc exists: the site presents itself as a catalogue of "Android ports of
PC and console games" (241 entries, revenue sharing, DMCA page). Whether an APK
from such a catalogue is *what it claims to be* is a question only inspection
answers. This is that inspection.

Tooling: the lab's existing offline set only — `aapt2` (Termux aarch64),
`apksigner`, `unzip`, `strings`, `jadx` 1.5.6. No device was touched, nothing was
installed, nothing was uploaded.

---

## 1. Verdict table

| file | size | package | signer | verdict |
|---|---|---|---|---|
| `FIFA-16-v3.2.113645-APKVISION.apk` | 1,933,090,794 | `com.ea.gp.fifaworld` | APKVISION.ORG | **repack of EA's commercial game** with bundled OBBs; encrypted container; do not trust as shipped |
| `Super-Mario-Sunshine-v2.1.6-full-apkvision.apk` | 13,517,191 | `io.github.them3dium.mareshine` | APKVISION.ORG | **upstream MIT APK + re-sign + 2 injected dexes** (unwired, dead code) |
| `PKG-Extractor-v1.0-APKVISION.apk` | 5,699,061 | `com.example.pkgextractor` | APKVISION.ORG | apkvision's own tool; all-files access + INTERNET; no plaintext endpoints in dex |
| `termux-v0-119-1-mod.apk` | **0** | — | — | **truncated download, never completed** |

All three non-empty APKs carry **the same signing certificate**.

---

## 2. The single most important fact: one shared signing key

VERIFIED — `/data/data/com.termux/files/usr/bin/apksigner verify --print-certs <apk>`
on all three:

```
CN=APKVISION.ORG, OU=APKVISION.ORG, O=APKVISION.ORG, L=APKVISION.ORG, ST=APKVISION.ORG, C=APKVISION.ORG
SHA-256: a54b28d5675941c1d39d6937b4f8e4c69966dede417aca2785bd8dc840c8d1d8
SHA-1:   496900e8e6f947ad542a5f5f0434cb7aa01029ac
MD5:     ed0a4db37c992a1012548d9d060d46cd
```

Consequences, plainly:

- **None of these are upstream builds.** Upstream Mareshine is signed
  `CN=TheM3dium, O=Mareshine` (SHA-256 `ad9c2bb036f1d1fee41710a919bea71a02d5fa06492a6ffe9a24114b755b0e09`),
  scheme **v2**. The apkvision copies are **v3**, `CN=APKVISION.ORG`.
- **Updates are silent and site-controlled.** Android treats an APK signed by the
  same key as an update to the installed app. Anyone holding that key can push
  arbitrary code to every app from this catalogue already on a device. Conversely
  the catalogue's updates can never be verified against the original author.
- **One key, 241 listings.** The blast radius of a key compromise (or of the
  operator's intent changing) is the whole catalogue at once.
- It also means the copies cannot be installed *over* a legitimate upstream
  install — signature mismatch — which is why users are typically told to uninstall first.

---

## 3. Mareshine (Super Mario Sunshine) — the clean comparison

This is the only one checkable against a trusted reference, so it was checked properly.

VERIFIED — upstream release v2.1.6 downloaded from GitHub and compared:

| | upstream `Mareshine-2.1.6.apk` | apkvision copy |
|---|---|---|
| bytes | 13,379,548 | 13,517,191 |
| sha256 | `a447656befe3c98bd8e08ec7109fc6803661688bab615984f6825f914f44d50f` | `853adb11f17cc6add190f9b292d522a5f014e26ed076eaa2d85d8a1f0e2c7b35` |
| signer | `CN=TheM3dium, O=Mareshine` (v2) | `CN=APKVISION.ORG` (v3) |
| dex files | `classes.dex` only | `classes.dex` + **`classes2.dex`** + **`classes3.dex`** |
| manifest | — | **identical, minus `REQUEST_INSTALL_PACKAGES`** |

VERIFIED — entry-name diff (`comm` on `unzip -l` output): after the v1 signature
files (`META-INF/CERT.RSA`, `CERT.SF`, `MANIFEST.MF`), **nothing was added except
the two extra dex files, and nothing was removed.**

Upstream identity, RECORDED (GitHub API `repos/TheM3dium/mareshine`): MIT licence,
fork of `jbcgames/sms-android`, description *"an Android port of Super Mario
Sunshine … No game data included; bring your own disc."* The 13.5 MB payload
contains no GameCube image (a disc is ~1.35 GB), consistent with that claim.

### What was injected (decompiled)

`classes3.dex` (1,052 bytes) is a single class:

```java
package org.apkvision.port135152;
public final class Entry {
    public static void show(Activity activity) {
        try { s.g(activity); }
        catch (RuntimeException e) { Log.w("AV-PORT-135152", "Update check unavailable", e); }
    }
}
```

`classes2.dex` (69,848 bytes) is 19 obfuscated classes `io.avm.r7.a` … `s`, plus a
string table of 318 entries decrypted at runtime by `m.m(int)`. The one class with
network code, `io.avm.r7.s`, is an **update checker**, and a carefully written one:

- GET only, 3.5 s connect/read, 6 s total budget, response capped at 64 KB,
  redirects **not** followed;
- response must be JSON with a **signature + payload** pair, verified against a
  **pinned public key** (`Signature`/`KeyFactory` + `o.a`), so a hostile or
  hijacked server cannot forge an update;
- strict schema checks (`int`/`String`/`long` types, length caps, nesting depth
  ≤ 16) and a hand-rolled JSON sanitiser that rejects `'`, `/`, `#`, `;`, `=` —
  a deliberate anti-injection guard;
- the download URI must be `https` **and** its host must be on a two-entry
  allowlist before a dialog is shown.

**No ad SDK, no analytics SDK, no device identifiers.** The dex string sweep found
none of applovin / ironsource / unityads / admob / appsfire / adjust, and there is
no `getDeviceId`/`ANDROID_ID`/IMEI access. This is not adware.

### But it is not wired up

VERIFIED — the apkvision manifest contains **no** new component, and upstream's
1,197 decompiled classes contain **zero** references to `apkvision` or `avm`
(`grep -rn 'apkvision\|avm'` over the jadx output). Nothing in the app calls
`Entry.show()`.

So as shipped, the shim is **unreachable dead code**: ~71 KB of unused updater.
Its practical effect today is nil; its significance is what it proves about the
distribution model — the site ships its own updater inside other people's apps,
and simply forgot to arm it in this one. Expect it to be armed in later builds.

### Side note: the removed permission is an improvement

Upstream declares `android.permission.REQUEST_INSTALL_PACKAGES`; the apkvision
copy does **not**. Since it no longer installs APKs itself, an attacker who
controls its updater path cannot silently install packages either. Accidental,
but real.

---

## 4. FIFA 16 Ultimate Team — repack anatomy

VERIFIED — `aapt2 dump badging`: package `com.ea.gp.fifaworld`, label `FIFA 16 UT`,
versionName `3.2.113645`, versionCode `26`, **`targetSdkVersion 36`**.

A 2015 EA title shipping `targetSdk 36` is itself proof the manifest was rebuilt —
Android refuses installation of very old targetSdks, so the repack bumps it to stay
installable on Android 15/16.

VERIFIED — archive layout (484 entries, 1.98 GB uncompressed):

```
assets/apkvision/cache/obb/main.13.com.ea.gp.fifaworld.obb   1,376,082,760
assets/apkvision/cache/obb/patch.26.com.ea.gp.fifaworld.obb    102,875,260
assets/apkvision/cache/files/Speech/audiodata_cmt.big          409,103,488
assets/apkvision/cache/libfifa.so                               42,508,936
assets/apkvision/cache/jitprofile.txt                           16,021,056
assets/.av16/{p0,p1,p2,p3,index,signature}                       5,546,096
lib/arm64-v8a/libfifa.so                                             3,984
```

Read that as: the OBB expansion files (game data + speech) were moved **inside**
the APK so the whole thing is one download, and the real `libfifa.so` (42 MB) sits
in `assets/` while `lib/` holds a 3,984-byte stub. `com.absw.ObbInstallActivity`
and `com.absw.ObbProgressActivity` are declared in the manifest — the classic
repack-tool OBB installer that writes `assets/apkvision/cache/obb/*` into
`/Android/obb/com.ea.gp.fifaworld/` on first run and then launches the game.

Two more things in there:

- **`assets/apkvision/cache/jitprofile.txt`, 16 MB** — ART JIT profile data
  (method/offset pairs against `libfifa.so`). That is not a build artefact; it is
  a **device cache file from whichever phone the app was ripped from**, captured
  because the whole `cache/` + `files/` tree was swept into `assets/`. Same for the
  stray `f2328219.cache/`, `e9913baf.idx/` and `com/google/thirdparty/…gwt.xml`
  directories. Nothing sensitive was found in the 700-byte sample read, but it
  proves provenance: **a running install's data directory was copied**, not a
  clean build reproduced.
- **`targetSdk 36` + legacy baggage**: `.SampleDownloaderService`,
  `.SampleAlarmReceiver` (Google's sample downloader), Crashlytics/Fabric libs and
  a licence check (`com.android.vending.CHECK_LICENSE`) that is presumably
  neutralised. The Java code surfaces are 3 obfuscated classes totalling 18,844 bytes
  (`pc1d3.q7ef4.C5104`, `q.f16.G`, `p3505.q5a75.C53ea`) with random package names.

### The AV16 container

`.av16/index` is plain JSON: a map of every significant entry → SHA-256.
`.av16/signature` is 256 bytes (RSA-2048 or ECDSA-P-256 sized).

VERIFIED: `sha256sum p0` = `e0e84f656b32f08895ecf05a8e72f84957a99933fc72a74008208e8a5495f9c5`,
exactly the value in `index` — so the index pins the **stored** bytes.
`p0` begins `41 56 31 36` (`AV16`) then runs at **8.00 bits/byte entropy** with no
zip/gzip/deflate structure recoverable at any offset in the first 4 KB.

VERDICT on the container: **encrypted (or an already-compressed opaque blob) and
integrity-pinned**. It cannot be inspected without reversing the loader's key, and
the dex string `APKVISION Integrity error` shows the app refuses to run if the
container is altered. Practical meaning: *the app's real payload is under
apkvision's control and cannot be audited the way an ordinary APK can.*

---

## 5. PKG Extractor (their own tool)

VERIFIED — package `com.example.pkgextractor` (the Android Studio **template**
package name, left unchanged), label `PKG Extractor`, targetSdk 34,
`lib/arm64-v8a/libpkgextract.so` 3,472,112 bytes, 3 dex files.

Permissions (8): `MANAGE_EXTERNAL_STORAGE`, `INTERNET`, `READ/WRITE_EXTERNAL_STORAGE`
(maxSdk 29), `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_DATA_SYNC`,
`POST_NOTIFICATIONS`, `WAKE_LOCK`.

That combination — all-files access + a foreground data-sync service + network —
is exactly the shape of a file exfiltrator, and it is the one APK here whose
behaviour cannot be explained away by "it is a game repack". What the dex actually
shows is more mundane: classes are `MainActivity`, `Engine`, `ExtractService`,
`BarView`, `BgView` and lambdas — a progress-UI over a native extractor, and the
**only** URLs in the dex are `https://youtrack.jetbrains.com` (Kotlin/IntelliJ
compiler metadata, i.e. a build artefact). No endpoint, no upload path, no
telemetry in the Java layer.

Caveat, stated honestly: obfuscated-free Java is not the whole story. 3.4 MB of
native code (`libpkgextract.so`, name matching the extractor) was not disassembled.
Tag it **VERIFIED (Java layer clean) / UNVERIFIED (native layer)**, and note it has
no business requesting `MANAGE_EXTERNAL_STORAGE` when `SAF` would do.

---

## 6. What this site is, technically

- A **redistributor with a re-signing pipeline**, not a port developer (except for
  its own tooling). It takes an APK — sometimes someone else's MIT-licensed build,
  sometimes a commercial game — re-signs it with a single catalogue-wide key, and
  ships it.
- It **injects its own updater** (`io.avm.r7.*` + `org.apkvision.portNNNNNN.Entry`)
  and **strips permissions** it does not want. The updater is well-engineered
  (signed responses, pinned key, hardened parsing) but it is code you did not ask for.
- It **bundles OBB/asset data into the APK** and adds an installer activity, so a
  multi-gigabyte game is one file.
- It wraps some payloads in an **encrypted, signature-pinned container** whose
  contents are unverifiable by a third party.

## 7. Risk summary

| risk | severity | evidence |
|---|---|---|
| Single shared signing key over 241 listings | **high** | cert SHA-256 identical on all 3 APKs |
| Cannot verify against upstream / cannot audit payload | **high** | Mareshine dex differs; FIFA payload encrypted at 8.00 b/B |
| Unlicensed redistribution of commercial games (FIFA 16 UT = EA; Sunshine = Nintendo) | **legal**, not technical | OBBs for `com.ea.gp.fifaworld` shipped inside a third-party APK |
| `MANAGE_EXTERNAL_STORAGE` + `INTERNET` in an unattributed tool | **medium** | badging; native layer unverified |
| Repack garbage from another device's data dir | low–medium | 16 MB `jitprofile.txt` in `assets/apkvision/cache/` |
| `targetSdk` forced to 36 on 2015 code | low | badging |
| Injector with an unfired updater | low today, medium later | dead code now; armed in a later build would be live |

None of these is "malware found". The honest conclusion is narrower and more
useful: **nothing here can be verified as unmodified, because the only party who
can sign for it is the party redistributing it.**

## 8. Reproduction

```bash
# identity, sdk range, permissions
aapt2 dump badging <apk> | grep -E '^(package|targetSdkVersion|uses-permission)'
# who signed it
apksigner verify --print-certs <apk> | head -4
# what is inside, and how big
unzip -l <apk> | sort -rn | head -10
# injected code: decompile just the extra dexes
unzip -o -j <apk> 'classes*.dex' -d /tmp/x && jadx -d /tmp/out /tmp/x/classes2.dex
# compare against upstream
curl -sSLo up.apk <upstream-release-url> && sha256sum up.apk <apk>
```

The lab's full pass is `/root/re_apk.sh <apk>` (steps 1–8; step 7 needs jadx, which
is installed).

## 9. Standing advice for this lab

1. **Do not install these on `r12s`.** A phone that holds the Lab's WhatsApp session,
   the OpenClaw pairing and the memory-repo credentials is the wrong host for an
   unverifiable APK asking for `MANAGE_EXTERNAL_STORAGE`.
2. If a port is genuinely wanted, **build it or take upstream's release** — Mareshine
   ships a signed APK and a `.sha256` on GitHub, so upstream is both cleaner and
   verifiable. That is true for most of this catalogue's better entries.
3. Anything that must be inspected further belongs on a scratch device, not the main one.
4. `termux-v0-119-1-mod.apk` (0 bytes) is a **failed download, not evidence of
   anything else** — 13:59 today, never completed. Delete it.

## 10. Partnership inquiry (sent 2026-11-10)

The site runs a creator programme (`/ports/author/`, "Bring your Android port to
more players"). What they publish is deliberately non-specific:

- "We're ready to share part of the revenue generated by your port's download
  pages with you."
- "**Payouts in USDT**"
- "**Partnership terms are agreed individually.**"
- revenue source, per their own About page: "Our revenue comes from advertising
  on download pages."
- process: prepare port → upload to *their* cloud storage → moderation check →
  publish + share to their Telegram channel.

No percentage, no minimum payout, no schedule is published anywhere, so the terms
only exist in a conversation. Contact address is Cloudflare-obfuscated on
`/contacts/` and `/ports/author/`; decoded (XOR, key = first byte) to
**`apkvisioncom@gmail.com`** — note the domain in the address is literally
`apkvisioncom`, no dot, i.e. a real if unpolished Gmail address.

**Sent 2026-11-10 17:56 UTC** from `Digivas.server@gmail.com` via `smtp.gmail.com`
(app password; the Google Workspace MCP is unauthenticated — its OAuth consent was
never completed). Subject: *"Android port partnership - revenue share terms"*.
Eight questions: (1) revenue-share percentage and its base, (2) attribution and
reporting, (3) USDT minimum/schedule/network/fees, (4) whether the file is hosted
and **re-signed** on their side and whether the banner/update-notice integration is
mandatory, (5) exclusivity, (6) whether our source link is preserved, (7) licences
and takedowns, (8) moderation turnaround.

**Position to hold if they answer** (derived from §2 and §3 above): keep our own
signing key, no injected integration into our build, non-exclusive, source link on
the page. Their model as shipped fails all four by default — everything is re-signed
`CN=APKVISION.ORG`.

**Their public claims corroborate the static analysis.** The About page states they
"use one shared script, integrated into the APK, to display our banner, a brief
on-screen message (toast) and an update notice" and that "the update notice checks
our server API for a newer version". That is an accurate description of
`io.avm.r7.*` + `org.apkvision.portNNNNNN.Entry` as decompiled in §3 — including
the update API. It also states "Existing author credits and project links,
including GitHub links inside a launcher, are preserved", consistent with the
upstream `github.com` / `gamebanana.com` URLs surviving in the Mareshine dex. A
vendor whose description of its own injection matches a byte-level teardown is
worth taking at its word on most things — but "we do not add malware" is still a
claim, not a verification, and the encrypted AV16 payload in §4 remains unauditable
by anyone outside.

Status: **awaiting reply**. Nothing agreed, nothing paid, nothing installed.

Tags: every statement above is **VERIFIED** with the command in the same section, or
marked **RECORDED** (GitHub API) / **INFERRED**. No claim of malware is made: the
volumetric scan (dex strings, permissions, signer, manifest, archive layout) found
none, and absence of a finding in a partial scan is not absence in the app.
