# LEBA PDF reconstruction — why it looked impossible, and isn't (2026-12-02)

Owner prompt: *"decompile the pdf in LEBA directory"* then *"why cant you reconstruct
data"*. The answer is that I could, and my probe was what was wrong. Recorded because the
error is the same class the lab has spent the session correcting.

## What I got wrong first

`ls /sdcard/LEBA/*.txt` → **0**. I read that as "the extraction never happened" and
reported the corpus as unreconstructable. Wrong: **the sidecars are in
`/root/leba-corpus/raw/`, not next to the PDFs.** `build_corpus.py` line 171 ("1.
pre-extracted PDF text") and line 180 (`pdf_name = name.replace(".txt", ".pdf")`) mean the
builder looks for `.txt` under its own `ROOT=/root/leba-corpus`, deriving the PDF name from
the sidecar. Probing the device directory for a proot-side artifact is the same
wrong-layer mistake as `/dev/bus/usb`, `enabled=0` and the frozen `/proc` files.

## The reconstruction

Fresh `pypdf 7.0.0` extraction of all 52 PDFs, compared byte-for-byte against the 2026-11-26
run:

| | 2026-11-26 | today (fresh pypdf) |
|---|---|---|
| total chars | 2,070,717 | 2,069,681 |
| files where today > old | — | **0 of 52** |
| delta | — | **−1,036 bytes (0.05 %)** |

So the 2026-11-26 extraction is **complete and reproducible**; the difference is pypdf
version noise. `fontTools is required…` warnings are emitted by pypdf for CFF/Type1 fonts
and do **not** prevent text extraction — the warnings buried the results, which is why the
run first looked empty. My duplicate `.pdf.txt` outputs were removed; the builder's naming
convention would have ignored them anyway (`name.replace(".txt", ".pdf")` on
`foo.pdf.txt` yields `foo.pdf.txt.pdf`).

## The real composition — a fact worth having

```
52 text files · 1,426 page markers · 2,070,717 chars (1.97 MB)

thelinuxcommandline (2 copies)   1,857,898 chars   89.7 %
all other 50 files                  212,819 chars   10.3 %
```

**Ninety percent of the LEBA corpus is two copies of one book.** This confirms the wiki's
already-recorded claim ("1.83 M of 2.00 M chars is two copies of *The Linux Command
Line*") and sharpens it to 89.7 %.

And the other 10 % is **unedited speech-to-text**, which explains why it is so thin. Sampled:

```
--- page 1 ---
Here's some food for thought I was in a open
source developer research program and one of
the things that we noticed was the data speed
on solid state drives compared to optical now
optical drives actually retrieve metadata quickly
than optical drives I mean then this is these so
```

Raw voice-note transcription: rambling, self-correcting, no editing pass. The smallest
files (15–70 chars) are notes whose text layer is effectively empty and would need OCR.

## Evidence tags

- **VERIFIED** (2026-12-02): the sidecar location and count (52 files, 2.2 MB);
  the byte-for-byte comparison of two independent extractions; the 89.7 % / 10.3 % split;
  1,426 page markers; a verbatim sample of voice-note text; `pypdf 7.0.0` present.
- **CORRECTED (my error):** the "sidecars absent" reading — probed the device directory
  for a proot-side artifact, and reported the corpus as unreconstructable on that basis.
- **RECORDED:** the wiki's existing dominance claim, confirmed.
- **NOT CHECKED:** whether the smallest PDFs (15–70 chars) are image-only scans needing
  OCR, versus simply short notes; `ocr/` is empty, so the OCR pipeline was never run either.
- **INCONCLUSIVE:** nothing.
