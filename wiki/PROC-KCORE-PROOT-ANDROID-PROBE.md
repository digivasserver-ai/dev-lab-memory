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
  builds it is typically not present. (The kernel-config cause itself is
  **INCONCLUSIVE** here — no `/proc/config.gz` probe was run; would settle with
  `adb shell 'ls -l /proc/config.gz; zcat /proc/config.gz 2>/dev/null | grep KCORE'`
  if that file is exposed.)
- **Does NOT validate the article's fix.** A 400 ms delay is unnecessary for a
  file that is not present. The general claim (that such a delay blocks memory
  snooping on other OSes) is **INCONCLUSIVE** — no veto-during-window test was
  run, and a delay alone is not a security boundary.
- **Never upgrade "not now" into "not relevant":** "this path does not exist on
  this device" is different from "the class of attack is irrelevant."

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

## Reproduction commands (bounded, read-only)
```
trap '' 36
/root/adb_main.sh shell getprop ro.product.device
/root/adb_main.sh shell 'ls -l /proc/kcore; dd if=/proc/kcore of=/dev/null bs=4096 count=2'
cat /proc/self/attr/current                 # proot: untrusted_app_27
/root/adb_main.sh shell cat /proc/self/attr/current   # device: u:r:shell:s0
```
