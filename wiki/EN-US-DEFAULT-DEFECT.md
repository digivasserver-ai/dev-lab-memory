# The en_US default is a defect in the reader (2026-11-30, VERIFIED)

**Kind:** device + local tool probe, read-only
**Status:** measurements VERIFIED; the "defect" framing is interpretation, tagged as such.

The instinct this records: *the defect is in the language, not the number.* It is —
and it is not in the machine's language. It is in the assumption the tooling was
written under.

## 1. There is no en_US on this phone

```
persist.sys.locale = en-ZA      # the user's locale
ro.product.locale  = en-GB      # the build locale
hw.locale          = (empty)
```

Two English dialects, neither American. Every doc, script or reader that treats
"default" as `en_US` is wrong here **before** it touches anything — and it will
never notice, because the mistake produces no error, only plausible output.

## 2. The default resource has no locale — its tag is literally `()`

`aapt2 dump resources` on a real APK from this lab (termuxrunner, 15 793 output lines):

| what | count |
|---|---|
| entries tagged `()` — the empty tag | **2 513** |
| occurrences of the word `default` anywhere | 43 |
| `en-US` | 0 |
| `en-rUS` | 0 |
| `en_US` | 0 |
| `(ru)` `(pt)` `(fr)` `(es)` `(de)` | 473 each |
| `(zu)` (isiZulu) | 76 |

Read that table twice. The vendor ships **473 Russian strings, 473 Portuguese, 76
Zulu — and zero English entries.** Not because English is missing: because
English *is* the empty tag. The unqualified resource is the default, and the
default is defined by **the absence of a locale**, not by being `en`.

Consequence: **English is the one language in that table with no name.** You
cannot ask for it. A tool that filters `grep 'en'` returns 0 rows and reports "no
English strings" — an empty probe read as zero, which is the cardinal sin of this
lab, baked into the file format itself. The correct query is "the rows with *no*
tag", i.e. you must match on absence.

## 3. Three spellings, never co-present

The same locale has three notations in one toolchain, and none of them appears in
the other layer's output:

- POSIX / C library: `en_US.UTF-8` (underscore, encoding suffix)
- BCP-47 / Java `Locale`: `en-US` (hyphen)
- Android resource qualifier: `en-rUS` (hyphen **plus `-r`** before the region)

`aapt2` here emitted `en-rUS`-shaped tags for regions (`zh-rTW`, `zh-rHK`,
`zh-rCN`) and would emit `en-rUS` for English-US — but this APK has no such row.
So a pipeline that speaks POSIX and a table that speaks `-r` notation will agree
about everything and communicate nothing. Translation errors across these three
notations are a **class** of bug, invisible because each layer is internally
consistent. This is the dialect thesis, measured.

## 4. The convergence — absence carries the default

Two unrelated vendors, one rule:

- **Samsung Rampart** (DECIPHERING-PACKED-SETTINGS): to disable a feature the
  vendor **deletes the settings key** instead of writing `0`. Absent = configured
  but not enforced.
- **Android resources** (measured here): the default value is the one with **no
  locale tag**. Absent = the baseline everything falls back to.

In both systems the most important word is the one that is not written. Any reader
that equates *absent* with *zero*, *missing* or *never configured* will invert the
meaning of the data while producing perfectly well-formed output.

## 5. Why this is a reader defect and not a machine defect

The format is precise and self-consistent: `()` unambiguously means "unqualified".
The failure enters when a reader supplies a default the format never claimed —
"unqualified must mean en_US, because I am American software." That is a **US
locale assumption encoded in a parser**, and it is the same shape as the
fingerprint-vs-permissions failure recorded in LISTENER-SURFACE: the name looked
right, a gate downstream decided otherwise, and nothing in the name said so.

**Interpretation (not verified):** a language model is the archetypal en_US
reader — trained to treat its own dialect's default as the unmarked universal, and
able to produce confident, well-formed output for a referent it never read. The
antidote is structural, not stylistic: match on absence explicitly, and tag the
claim.

## 5b. The default is authority, not a license

Worth sharpening the word, because it decides who can act. The unmarked default
behaves like a **grant**: it authorises a reader to assume date order, decimal
separator, collation order, plural rules and first-day-of-week without ever
asking. In `en-ZA`/`en-GB` several of those assumptions are simply wrong.

But a *license* has a granter, a text, and a revocation path. The `en_US` default
has none of the three — which makes it worse than a licence, not better. The
accurate words are **custom** (an unwritten rule that binds by being unexamined)
or **easement** (a right of way nobody remembers granting and nobody can revoke).

And it is not even a stable authority — it is **per-process policy**:

```
$ adb shell cmd locale
  set-app-locales <PACKAGE_NAME> [--user] [--locales <LOCALE_INFO>] [--delegate <FROM_DELEGATE>]
```
(VERIFIED 2026-11-30: the per-app locale command exists on this device, i.e.
Android 13+ per-app languages.)

So any component may repoint the meaning of "the default" for its own process.
One unqualified string therefore carries N simultaneous meanings on one phone.
The default is not neutrality — it is **whoever last set it**, and that is exactly
why a reader must resolve it explicitly rather than inherit it.

## 6. Reproduce

```bash
trap '' 36
adb -s 192.168.1.61:5555 shell 'getprop persist.sys.locale; getprop ro.product.locale'
A=/data/data/com.termux/files/usr/bin/aapt2
$A dump resources <apk> > /tmp/opencode/aapt2_res.txt
grep -cE '^\s+\(\) ' /tmp/opencode/aapt2_res.txt      # the default's real tag
grep -c 'en-'         /tmp/opencode/aapt2_res.txt      # typically 0
```
