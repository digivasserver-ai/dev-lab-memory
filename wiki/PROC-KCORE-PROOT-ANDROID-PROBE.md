# /proc/kcore access — proot + Android layer probe (2026-11-29)

**Built 2026-11-29 from a read-only probe, not from the article that prompted it.**
Question: does the proot/Android layer offer a genuine solve for the "memory
snooper" claim that an attacker can dump kernel memory via `/proc/kcore` unless
OS designers insert a ~400 ms delay after opening a memory object?

## The claim being tested (RECORDED, unverified source)
Article text supplied by the owner, posted 2026-11-26: a ~400 ms delay after a
process opens a memory object would let security software detect and block
unauthorised access; example `dd if=/proc/kcore of=/dev/null bs=4096 count=2`.
The article snippet was truncated, no independent source was given, and the
delay-veto design is an opinion, **not** a verified capability. The `dd` example
is not a working claim to evaluate (no complete output was supplied).

## What was actually probed (VERIFIED, read-only, no state change)
Commands run with `trap '' 36` first (signal-36 protection), batched into one
shell call per layer. Identity via `ro.product.device` = `r12s` (the lab phone,
NOT the UBX i9100 / MSM8909 device from the pasted build notes).

### Proot layer (inside Termux proot)
| probe | result |
|---|---|
| `ls -l /proc/kcore` | `No such file or directory` (rc=2) |
| `dd if=/proc/kcore of=/dev/null bs=4096 count=2` | `failed to open ... No such file or directory` (rc=1) |
| `cat /proc/self/attr/current` | `u:r:untrusted_app_27:s0:c130,c257,c512,c768` |
| `grep -w proc /proc/mounts` | `proc /proc proc rw,relatime,gid=3009,hidepid=invisible 0 0` |

=> In this proot `/proc/kcore` **does not exist at all**. A read fails at open,
before any timing window could matter.

### Android/shell layer (over adb, uid 2000)
| probe | result |
|---|---|
| `getprop ro.product.device` | `r12s` (identity confirmed) |
| `ls -l /proc/kcore` | `No such file or directory` (rc=1) |
| `dd if=/proc/kcore of=/dev/null bs=4096 count=2` | `No such file or directory`, 0 bytes copied (rc=1) |
| `id` / `cat /proc/self/attr/current` | `uid=2000(shell) ... context=u:r:shell:s0` |
| `grep -w proc /proc/mounts` | `proc /proc proc rw,relatime,gid=3009,hidepid=invisible 0 0` |

=> Even as adb shell (uid 2000, `u:r:shell:s0`), `/proc/kcore` is absent. The
proc mount carries `hidepid=invisible`.

## What this means / does not mean
- **VERIFIED:** on this device (SM-S721B / `r12s`, Android 17) neither the proot
  nor the adb-shell layer exposes `/proc/kcore`. The specific `dd` example from
  the article cannot be reproduced here — it fails at open, not at a policy
  delay. This is an absence with an explanation: `/proc/kcore` is a kernel
  config/`CONFIG_PROC_KCORE` + SELinux/LSM property; on production Samsung
  builds it is typically not present. **The kernel-config cause is now VERIFIED
  2026-11-29**: `/proc/config.gz` exists (61 327 bytes), and
  `zcat /proc/config.gz | grep KCORE` prints `# CONFIG_PROC_KCORE is not set`.
  So the file is compiled out of this kernel — the absence is by build config,
  not an SELinux denial at access time. Related: `# CONFIG_STRICT_DEVMEM is not
  set` also printed; `/dev/mem` and `/dev/kmem` are absent at the filesystem
  level, and `/proc/kmsg` is `Permission denied` for shell. Boot state
  `verifiedbootstate=green`, `flash.locked=1`, `veritymode=enforcing`,
  `getenforce=Enforcing` (`/sys/fs/selinux/enforce` = 1).
- **Does NOT validate the article's fix.** A 400 ms delay is unnecessary for a
  file that is not present. The general claim (that such a delay blocks memory
  snooping on other OSes) is **INCONCLUSIVE** — no veto-during-window test was
  run, and a delay alone is not a security boundary.
- **Never upgrade "not now" into "not relevant":** "this path does not exist on
  this device" is different from "the class of attack is irrelevant."

## The genuine solve (2026-11-29, VERIFIED for this device)
The proot/Android layer **does** offer a genuine solve — but it is *prevention by
build config*, not the article's 400 ms delay:

1. **No kcore to snoop** — `CONFIG_PROC_KCORE is not set` compiles the interface
   out of the kernel. No open, no timing window, nothing to detect. This is the
   strongest possible mitigation and it is already in place on `r12s`.
2. **No raw-memory device nodes** — `/dev/mem`, `/dev/kmem` absent;
   `/proc/kmsg` denied to shell. The attack surface the article demonstrates is
   not reachable from either the proot (`u:r:untrusted_app_27`) or adb shell
   (`u:r:shell:s0`).
3. **Defence in depth, not the fix** — `hidepid=invisible` on proc, SELinux
   Enforcing, verified boot green / verity enforcing / bootloader locked. These
   make *privilege escalation to the point where kcore could be read* hard, but
   the primary solve is (1) and (2).

**What this does NOT solve:** the article's general OS-design claim for systems
that *do* build kcore (e.g. the `root@rl5` host in the pasted snippet). A 400 ms
delay is still an UNVERIFIED opinion there — a delay without a veto authority is
not a security boundary. On this device it is moot. This is "not reachable
here", **not** "the class of attack is irrelevant".

New probe (batched, `trap '' 36`, no state change):
```
/root/adb_main.sh shell 'ls -l /proc/config.gz; zcat /proc/config.gz | grep -E "CONFIG_PROC_KCORE|CONFIG_STRICT_DEVMEM"'
/root/adb_main.sh shell 'ls -l /dev/mem /dev/kmem /proc/kcore /proc/kmsg /proc/meminfo'
/root/adb_main.sh shell 'getenforce; getprop ro.boot.verifiedbootstate; getprop ro.boot.flash.locked; getprop ro.boot.veritymode'
```

## Skimatic (design only, UNVERIFIED)
```
process opens memory object (e.g. /proc/kcore)
        |
        v
[ kernel open hook ] --records--> audit event (pid, uid, path, time)
        |
        v
[ ~400 ms hold ] ---> policy engine: allowed? signed? trusted?
        |                   |
        |             block/deny -> EACCES + alert
        v
read proceeds only if allowed
```
Hard part: who evaluates during the window and what authority lets them veto.
Not implemented, not tested, not a claim about this device.

### Local sandbox PoC of the skimatic (BUILT + 9/9 TESTS PASS 2026-11-29)
Owner asked to "set it up in a sandbox"; scope chosen = skimatic PoC, isolated
local dir, no network, no device changes. Built at `/root/skimatic_sandbox/`:
`README.md`, `skimatic.py` (stdlib-only simulator: fake MemoryObject, AuditLog
with SHA-256-chained events, `Skimatic.open_and_read` = open → audit → hold →
policy → read/deny, injected sleeper so tests do not really wait),
`test_skimatic.py`, `run.sh` (`trap '' 36` wrapper). Run:
`/root/skimatic_sandbox/run.sh` → **PASS 9/9, rc=0**.

What the tests PROVE (VERIFIED, simulation only):
1. A 400 ms hold with **no** policy still returns the "kernel memory" bytes —
   a delay alone does **not** block an unauthorized read.
2. The same hold **with** a veto policy denies an untrusted uid (uid 10490) with
   `PermissionError` and records `decision=denied` in the chained audit log.
3. A trusted uid (2000) is allowed under the same policy; allow-all never blocks.
4. The hold is actually consulted (sleeper sees `0.4` s; zero delay ⇒ no hold).

What it does NOT prove: any real kernel/LSM hook, parallel-open resistance, or
capability on this device. It is a userspace simulation. On `r12s` the genuine
solve remains "kcore is compiled out" — this sandbox exists to make the
article's proposed mechanism testable, not to claim it is deployed.

Go-to-market / adoption cost (RECORDED external advice, 2026-11-29): owner
supplied a cost table (downstream patch 2–3 mo / $40k–$70k; upstream LSM rewrite
9–18 mo / $150k–$300k; distro feature 1.5–3 y / $300k–$600k+; commercial product
2–3 y / $1M+), positioning advice ("defence-in-depth speed bump, not a fix";
buyer = CISOs/distros; need benchmarks + EDR integration + bypass story), and a
bypass checklist (`io_uring`, `openat2`, `splice`, `process_vm_readv`, `/dev/mem`,
`kexec`) plus a proposed LSM `security_file_open` / eBPF-fanotify rewrite.
Archived verbatim-as-advice at `/root/skimatic_sandbox/GTM-AND-ADOPTION-COST.md`
(local private git, commit `2537901`). **Not verified, no spend, no upstream
posting.** On `r12s` the object does not exist, so the bypass list is not
testable here — INCONCLUSIVE, not zero.

Event-stream driver (added on owner request "run simulated events"):
`/root/skimatic_sandbox/simulate_events.py` prints a readable 5-event stream
(trusted uid 2000 vs untrusted uid 10490, fake `/proc/kcore` and `/dev/mem`
labels) with per-event hold, decision, and SHA-256 audit digest. Run:
`/root/bin/python3 /root/skimatic_sandbox/simulate_events.py` → **VERIFIED
2026-11-29 rc=0**: 5 events, 2 ALLOWED / 3 DENIED by `deny_untrusted`,
`audit chain intact: True`. No real sleep (injected no-op sleeper), no device
access, no network, no PII.

## Reproduction commands (bounded, read-only)
```
trap '' 36
/root/adb_main.sh shell getprop ro.product.device
/root/adb_main.sh shell 'ls -l /proc/kcore; dd if=/proc/kcore of=/dev/null bs=4096 count=2'
cat /proc/self/attr/current                 # proot: untrusted_app_27
/root/adb_main.sh shell cat /proc/self/attr/current   # device: u:r:shell:s0
```
