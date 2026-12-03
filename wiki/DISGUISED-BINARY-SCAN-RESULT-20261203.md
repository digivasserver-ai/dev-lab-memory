# The disguised-binary scan — what the surviving log actually proves (2026-12-03)

**Context:** yesterday's `SECRET-BINARY-SWEEP-20261202.md` reported **"158 disguised ELF
files"** and then corrected that to "my classifier's false positives" — without ever
explaining *the mechanism*. The cancelled scan's log survived the server restart
(`/tmp/opencode/secretbin/scan.log`, 12,702 B, mtime 2026-12-02 21:44) and it settles it
properly. This doc exists because the log was nearly lost with the restart.

## What the log contains

The scan covered four roots. **It completed two of them.**

| root | scanned | "disguised" | what it turned out to be |
|---|---|---|---|
| `/sdcard/Download` | 440 | **2** | **2 REAL disguised binaries** — the `.ko` kernel modules |
| `/data/local/tmp` | 1408 | **158** | one 266 MB ffmpeg/glib install, ~80 % of it symlink aliases |
| `/tmp/opencode` | — | — | **NEVER SCANNED** |
| `/root/bin` | — | — | **NEVER SCANNED** |

## Finding 1 — the mechanism, which yesterday's correction got right but left unexplained

**The 158 were double-counted because `os.path.getsize()` follows symlinks.**

```code
glslangValidator (7 B)   -> glslang
reset           (4 B)   -> tset
python          (10 B)  -> python3.14
python3         (10 B)  -> python3.14
libavcodec.so.62 (23 B) -> libavcodec.so.62.28.103   (reported as 14,059,312 B)
libgif.so.7     (15 B)  -> libgif.so.7.2.0
libvpx.so.12    (16 B)  -> libvpx.so.12.1.0
```

A versioned-alias symlink is **4–23 bytes long**. `getsize()` dereferences it, so the walk
read the *target's* size (14 MB) and attributed it to a path whose extension is `.62` or
`.103` — which the extension census cannot classify, so it flagged it. The scan then walked
the target too and counted the same library twice.

So of the 158: **125 were symlink aliases, 33 were real files with misleading extensions.**
The yesterday correction ("false positives") was the right conclusion; the reason was never
written down, which is exactly the gap this doc closes.

## Finding 2 — what is actually in `/data/local/tmp/ffmpeg`

```code
real ELF files        : 327
total size            : 265.8 MB
of which symlinked    : 125 of the 158 the scan flagged
```

It is **one media toolchain, not 158 suspect objects**: `ffmpeg` (399,016 B), `ffprobe`,
`x264`, `SvtAv1EncApp`, `vpx`, `dav1d`, `rubberband`, `vmaf`, plus glib/cairo/ncurses/
sqlite3/openssl/vulkan/xml2/libjpeg/libturbojpeg — the standard dependency set of a
statically-linked ffmpeg build. Provenance: it is the tool the Gemini-Live pipeline
(`wiki/GEMINI-LIVE.md`, 2026-11-18) pulls frames and audio through.

## Finding 3 — the two things that ARE genuinely disguised

```code
/sdcard/Download/android12-5.10_kernelpatch.ko   172,448 B
/sdcard/Download/android17-6.18_kernelpatch.ko   179,296 B
```

Both carry ELF magic behind a `.ko` extension, are **not** symlinks, and are the two
`kernelpatch-lkm` objects already recorded in `SECRET-BINARY-SWEEP-20261202.md`
(`vermagic=5.10.252-dirty` / `6.18.32-4k-…`, string `"kernelpatch-lkm: patch
sys_call_table[%d] failed: %d"`). **These are the only genuinely disguised binaries the
completed scan found** — and they were already known, already recorded, and already
established as unloadable (vermagic mismatch against `6.1.162-android14-11`, plus no root).

## What remains open, and it is the bigger half

**`/tmp/opencode` (1.1 GB, ≥400 ELF objects) and `/root/bin` were never scanned.** So the
question "is there a disguised binary anywhere" is **still INCONCLUSIVE**, not negative —
the two roots most likely to hide something are the two that never ran. Yesterday's
statement that the wide sweep was killed by signal 36 is now more precise: **it was killed
mid-walk, after two of four roots, and the log is the only surviving record of those two.**

## Evidence tags

- **VERIFIED** (2026-12-03, read-only): the log's size, mtime and contents · the 440/2 and
  1408/158 per-root tallies · 327 real ELF files totalling 265.8 MB under
  `/data/local/tmp/ffmpeg` · 125 of the 158 flagged entries are symlinks · the four
  symlink examples with their true byte sizes · `libavcodec.so.62` reporting
  14,059,312 B against a 23-byte `lstat` size · the two `.ko` paths, sizes and that they
  are not symlinks.
- **CORRECTED (my own, from yesterday):** "158 disguised files are false positives" was
  true but unexplained. The mechanism is symlink dereferencing in `getsize()`, producing
  125 duplicate entries; only 33 of the 158 were real mislabelled files.
- **RECORDED:** the ffmpeg install is the Gemini-Live pipeline's dependency set
  (`wiki/GEMINI-LIVE.md`), so it has provenance.
- **INCONCLUSIVE:** `/tmp/opencode` and `/root/bin` — never scanned, so no all-roots
  negative claim exists. 1.1 GB and ≥400 ELF objects are unexamined.
- **NOT CLAIMED:** that the device holds no disguised binary anywhere. Two roots are
  unexamined.

## Companion

`wiki/SECRET-BINARY-SWEEP-20261202.md` (the sweep this corrects) ·
`wiki/GEMINI-LIVE.md` (the ffmpeg toolchain's provenance) ·
`wiki/WHY-THE-ATTACKS-WERE-EVADED-20261202.md` (why the `.ko` files are inert).
