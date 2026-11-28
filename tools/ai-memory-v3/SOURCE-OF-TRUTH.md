# AI Memory V3 source snapshot — 2026-11-28

**Authority:** `/root/ai_memory_v3/` is the live source (supervised sweep uses it).
This directory is a **snapshot mirrored into the memory repo** so the code that
produced the integrity fixes survives with the study, not just the write-up.
Do not edit this copy as a way to change the running system: edit the live files,
rerun the suites, then refresh this snapshot and its hashes.

Snapshot taken after all six fresh-eyes fixes, both suites passing, live
`VERIFY OK`, and repro scripts producing corrected output. See
`wiki/V3-BUG-STUDY.md` §5 for the evidence.

| file | SHA-256 |
|---|---|
| `memory_v3.py` | `5994c0377935f068f1991270430398a47707a152de8de74a6bd7ba4ee5fbe3db` |
| `README.md` | `bd9b34c8cdb9321dc5e946bae9d25ab4f3893f5fd5b4e9e1166853e91f1718c6` |
| `rosette.py` | `21092284ca71ab6b066d9f98ef3514ab747faa3f937337fc54ad3f001d6feb87` |
| `sweep.sh` | `8ba1f4f4085bb2889d0671f3691cb6c942b8630f28d5fce85e9d289d80c927ec` |
| `test_rosette.py` | `6a3256a96b294c64a6760bb396c709a869f204e3805aae11893867e66806db8b` |
| `test_v3.py` | `dc13a1c90f73439957172e14a9d0e7072fd0a7439a31646739db61d6c793e4da` |

**Drift check:** `sha256sum /root/ai_memory_v3/{memory_v3.py,README.md,rosette.py,sweep.sh,test_rosette.py,test_v3.py}`
and compare with the table; any difference means the live system moved after
this snapshot (the watchdog keeps the sweep running, but it does not edit code).

**Restore (only if the live dir is lost):** copy these files back to
`/root/ai_memory_v3/`, make `sweep.sh` executable, then
`cd /root/ai_memory_v3 && /root/bin/python3 test_v3.py &&
/root/bin/python3 test_rosette.py &&
V3_DIR=/root/ai_memory_v3 /root/bin/python3 memory_v3.py verify`
before re-registering the watchdog service.
