# Metadata tier — where data calls actually cost

**Status: VERIFIED 2026-10-09** — every number below measured this session by
`/root/devspace/scripts/latency_bench.py` (60 samples each, one process; signal 36 kills
3–15% of attached short-lived children, so a shell loop would have measured signal-36
noise instead of latency).

Concept under test (user): keep frequently-called metadata in a fast local tier — the way
optical media keeps its index near-instantly retrievable — instead of re-deriving it over
the device link each time. The user also asked whether the external USB SSD could host that
tier.

## The measurement

| call | p50 | p95 | vs local read |
|---|---|---|---|
| `MEMORY-CORE.md` (4.4 KB) local read | **0.371 ms** | 0.692 | — |
| `MEMORY.md` (89 KB) local read | 0.423 ms | 0.953 | — |
| `app_audit_20261009.json` (148 KB) local read | 0.434 ms | 0.816 | — |
| `echo x` over adb (trivial) | **155 ms** | 176 | **419×** |
| `getprop ro.product.device` | 176 ms | 201 | 475× |
| `settings get secure default_input_method` | 203 ms | 231 | 547× |
| `pm list packages -3` (185 packages) | 219 ms | 367 | 590× |
| `dumpsys package` (12 MB, the derivation) | **6 149 ms** | — | 16 570× |
| `json.load` of the committed audit (same answers) | 0.0 ms | — | — |

Two independent costs stack:

1. **Transport** — a trivial `echo` over adb costs 155 ms. Every device call pays that
   before doing any work, so there is no such thing as a cheap device call.
2. **Derivation** — answering "what does this app do" by `dumpsys package` costs 6.1 s and
   a 12 MB write. Reading the already-parsed answer costs 0 ms and 148 KB.

## The external USB answer: no

Two USB volumes were plugged in and visible to the phone during the test
(`70402EB4402E8148`, `64703A88703A614A`), both `ntfs3`, mounted
**`ro,dirsync,nosuid,nodev,noexec,noatime`**. *Since then both report `unmounted`
(`sm list-volumes` → `unmounted`, zero `media_rw` mounts left) while the `sdf` block device
is still present — the drive is attached but Android has released it.* The finding is
unchanged either way: they cannot host this lab's metadata tier.

- **`ro`** — the lab cannot write to them, so they cannot be a cache.
- **`/mnt/media_rw/*` is Permission denied** for uid 2000 (the adb shell). They are gated to
  the `media_rw` group (gid 1077); only a user-visible app in that group or root can read
  them.
- **Invisible to the proot** — `/mnt/media_rw/` does not exist inside the proot at all.
- ntfs3 over USB-OTG would add its own latency, defeating the purpose even if writable.

A read-only drive the lab cannot address is not a storage tier, whatever its capacity.

## What the internal flash already gives

`/` (and therefore `/root`) is `/dev/block/dm-63`, **f2fs**, mounted with
`compress_algorithm=lz4`, `inline_data`, `inline_dentry`, `lookup_mode=perf`,
`compress_mode=user`. That is the closest thing to the optical-media intuition:

- **`inline_data`** stores a small file's contents *inside its inode*, so reading it never
  touches a data block. `MEMORY-CORE.md` at 4.4 KB is squarely in that regime — its read is
  not meaningfully more expensive than its own metadata.
- **`lz4` + `compress_mode=user`** means the "dead space" is recoverable by compression
  rather than by moving data to another device.

So the fast tier already exists locally. The 475–590× penalty is paid only when a call
crosses to the device.

## The rule this produces

**Read locally; never re-derive what is already parsed.**

- Anything the lab will ask more than once gets written down *parsed*, as JSON, in the
  repo — `wiki/android/app_audit_20261009.json` (148 KB) replaced a 12 MB `dumpsys` and
  every future query against it.
- `[V]`-tagged facts in `MEMORY-CORE.md` carry their refresh command on the same line, so
  re-verification is one deliberate call rather than a habit.
- A single device call is ~500× a local read, so a plan that makes ten device calls to
  answer something a local file already answers is wrong by three orders of magnitude.

## Read AND write (the original question, now answered)

`/root/devspace/scripts/rw_bench.py` — 40 samples, one process, same 4 KB payload for every
row so they are directly comparable. **Write was missing from the first bench; this is it.**

| operation on local `/` (f2fs) | p50 | vs local read |
|---|---|---|
| read 4 KB | **0.386 ms** | 1× |
| write 4 KB (plain) | **0.380 ms** | 0.98× |
| write 4 KB (atomic: mkstemp+chmod+rename) | 0.756 ms | 1.96× |
| read 148 KB | 0.426 ms | 1.1× |
| write 148 KB (atomic) | 0.979 ms | 2.5× |
| write 4 MB | 2.218 ms | 5.7× |
| **adb push 4 KB → device** | **129.8 ms** | **336×** |
| **adb pull 4 KB ← device** | **198.4 ms** | **513×** |

Write amplification is 1.00–1.02× for every size tested — the filesystem is not silently
inflating small writes, so "keep the metadata local" costs the bytes you would expect.

**The finding that matters for the original concept:** on this filesystem a write costs
*the same as a read* (0.98×). So caching metadata locally is free in **both** directions, and
only crossing to the device costs — 336× to write out, 513× to read back. The atomic-write
pattern the lab mandates for every generated file costs ~2× a plain write and is still
sub-millisecond, i.e. **the safety rule is effectively free.**

This was the whole point and the first bench missed it: it measured reads only. The concept
being tested was read *and* write.

## Reproduce

```
python3 /root/devspace/scripts/latency_bench.py    # ~2 min, 60 samples per row
```

## Limitations

- Benchmarks ran against **one** adb transport over wireless debugging; a USB transport
  would cut the 155 ms floor, but the derivation cost (6.1 s) is transport-independent and
  dominates anyway.
- `json.load` measured at "0.0 ms" is a rounding artefact of `perf_counter` at this scale —
  treat it as "an order of magnitude below the 155 ms floor", not as literal zero.
- The USB drives were probed read-only *as mounted on 2026-10-09*, and unmounted later
  the same day. A reformat would change the `ro`; nothing
  here says NTFS could never be used, only that as they are now they cannot be written
  and cannot even be read by this lab's uid.
