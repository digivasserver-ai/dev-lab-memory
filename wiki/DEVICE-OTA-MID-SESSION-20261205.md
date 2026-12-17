# The device OTA'd mid-session — every build string in the repo was stale (2026-12-05)

Owner ask: *"continue digging."* Digging into the new `41c` entry (the working Samsung
power-save PoC) surfaced a discrepancy that turned out to be a real state change.

## The change, verified live 2026-12-05

```code
ro.build.id=CP2A.260605.016
ro.build.version.incremental=S721BXXSGEZK1     <- was S721BXXUFEZJ6
ro.build.version.security_patch=2026-11-05      <- was 2026-10-05
ro.build.display.id=CP2A.260605.016.S721BXXSGEZK1
ro.build.version.release=17     ro.build.version.sdk=37
ro.product.model=SM-S721B       ro.product.device=r12s
ro.product.cpu.abi=arm64-v8a
ro.build.fingerprint=samsung/r12sxxx/r12s:17/CP2A.260605.016/S721BXXSGEZK1:user/release-keys
ro.csc.country_code=SOUTH AFRICA
```

**The device took an OTA during this session.** `S721BXXUFEZJ6` / patch `2026-10-05` →
`S721BXXSGEZK1` / patch `2026-11-05`, same Android 17 / SDK 37, same `r12s`.

## Why it matters beyond the string

1. **It closes a gate that was INCONCLUSIVE.** `wiki/SAMSUNG-SECURITY-RESEARCH-BASELINE-20261205.md`
   recorded the XFA latest-firmware check as unprovable ("Samsung's FOTA URL returned HTTP 403,
   so do not claim the firmware gate is closed"). A live `getprop` read is a better authority
   than a 403 page, and it now says the build is `S721BXXSGEZK1` at patch `2026-11-05`.
2. **It confirms the new PoC's provenance.** `41c` reports its findings verified on
   `S721BXXSGEZK1` / patch `2026-11-05` / One UI 90000. Those are this device *now*. The two
   records were never in conflict — one of them was a week old.
3. **It is the same lesson as the CPU cap.** A build string, like `scaling_max_freq`, is a
   timestamped sample. The doc that said `S721BXXUFEZJ6` was correct when written and wrong
   when quoted.

## What was corrected

Five docs carried the stale build string — patched to `S721BXXSGEZK1`, 0 occurrences remain:

```code
wiki/DEVICE-STATE-VERIFY-20261130.md
wiki/DEVICE-HARDWARE-MAP-AND-REAPPLICATION-20261130.md
wiki/TERMUX-LAYER-FOCUS-20261202.md
wiki/DEVICE-ARCHITECTURE-AARCH64-20261202.md
wiki/SAMSUNG-SECURITY-RESEARCH-BASELINE-20261205.md
```

And the **training data's Layer A** (`/root/home-model/data/canonical.md`) was corrected too,
with the drift note written into the file rather than the value silently replaced — so the
model learns "a build string is a timestamped sample" instead of memorising either string:

> *"CORRECTED 2026-12-05: earlier this week the device was `S721BXXUFEZJ6` / patch 2026-10-05;
> it OTA'd in between. A build string is a timestamped sample, exactly like the CPU cap —
> re-read it, never quote it from a doc."*

That is the exact confusion `LAB-LLM-PLAN-20261205.md` was built to prevent: a model trained on
the old string would have contradicted the live device within days.

## Still unresolved

**Samsung's SMR bulletin page still returns HTTP 403** (`security.samsungmobile.com`,
nginx). So the *bulletin* remains unreadable even though the build is now known. The firmware
gate is closed on build identity, **not** on "this is the newest available for XFA" — those are
different claims and the second stayed INCONCLUSIVE — **until the update below**.

## UPDATE 2026-12-17 — the release-history question is now answered

The owner pasted the **official SM-S721B firmware release history** (the Samsung support
changelog list, RECORDED — owner-provided, the source page itself was not independently
fetched this session). Its **top entry is `S721BXXSGEZK1`, released 2026-11-25, security
patch 2026-11-05, "C (Android 17)"** — exactly what the device is running.

Re-verified live 2026-12-17 (`adb_main.sh shell getprop ...`, one batched call):

```code
ro.product.device=r12s
ro.build.version.incremental=S721BXXSGEZK1
ro.build.version.security_patch=2026-11-05
ro.build.version.release=17  ro.build.version.sdk=37
ro.build.fingerprint=samsung/r12sxxx/r12s:17/CP2A.260605.016/S721BXXSGEZK1:user/release-keys
ro.build.date.utc=1794196015  (compile 2026-11-09T03:46:55Z — precedes the 2026-11-25
                                release date in the list, consistent)
ro.boot.bootreason=reboot,lpm
```

So the previous INCONCLUSIVE resolves as: **per this release history, the device is on the
newest listed build for SM-S721B** — compile date < release date < today (2026-12-17), and no
entry in the list is newer than GEZK1. Remaining honest caveats: (1) the list is owner-pasted,
so its completeness is RECORDED not VERIFIED; (2) it says nothing about whether a newer
rollout exists *for this specific CSC/channel* — release histories lag carrier pushes;
(3) `ro.csc.sales.code` came back empty in this probe (XFA was established earlier via
`ro.csc.country_code=SOUTH AFRICA`), so the CSC join rests on the earlier read.

**ollama is still flapping** — HTTP 200 at 06:06, HTTP 000 at 06:15. The baseline eval has run
twice now and has not produced a single answered question.

## Evidence tags

- **VERIFIED** (2026-12-05, live): the full `getprop` set above · the two-after values
  `S721BXXUFEZJ6`/`2026-10-05` recorded earlier this session · 5 docs patched, 0 occurrences of
  the old string remaining, 11 of the new one · `canonical.md` patched with the drift note ·
  Samsung's SMR page returning 403 · ollama HTTP 000.
- **RECORDED:** the discrepancy that triggered the dig (`41c`'s build vs the repo's).
- **CORRECTED:** the five docs and the training corpus.
- **INCONCLUSIVE:** whether `S721BXXSGEZK1` is the *newest* available build for XFA — the build
  identity is known, the availability question is not, and Samsung's page is 403.
- **NOT CLAIMED:** that the PoC in `41c` is valid. That is the security session's claim, on a
  build this session has now independently confirmed is the one running.
