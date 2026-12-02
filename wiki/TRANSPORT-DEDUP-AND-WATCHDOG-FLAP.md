# Transport de-duplication and "flapping" that is really an edit

**Built 2026-12-02, VERIFIED read-only.** Two small techniques worth having:
one proves two ADB transports are the same phone, the other stops you
misreading an edit-triggered restart as a crash loop.

## 1. Two transports, one device — the `boot_id` anchor

`adb devices -l` on the lab phone shows **two** entries for the **same**
physical device:

```
192.168.1.68:42903   device product:r12sxxx model:SM_S721B device:r12s transport_id:8
emulator-5554        device product:r12sxxx model:SM_S721B device:r12s transport_id:7
```

`emulator-5554` here is the **USB** transport, not an emulator (F-002 /
`usb_adb.py` note). Transport *names* are not identity — `ro.product.device`
is (`r12s`).

A stronger, **PII-free** proof than the name is the kernel boot id, which is
identical on every transport that reaches the same running kernel:

```sh
for t in emulator-5554 192.168.1.68:42903; do
  printf '%-22s boot_id=%s\n' "$t" \
    "$(adb -s $t shell cat /proc/sys/kernel/random/boot_id | tr -d '\r')"
done
```

**VERIFIED 2026-12-02:** both printed
`8f5bad77-0efc-4d52-bb3a-fe09e849ffa8`.

Why prefer this over `adb get-serialno`: the serial number is a device
identifier (evidence-gate sensitive, F-014), while a boot id is a per-boot
random UUID that carries no PII and still proves "same instance, not a second
phone". **Different boot_ids = two devices** — that is the discriminator you
actually want when a second handset appears on the transport list.

## 2. A watchdog "flap" that was a file edit

Observed pattern:

```
10:01:36Z in-house alert DOWN (no process matching '/root/bin/python3 /root/inhouse_alert.py --watch') - restarting
10:01:40Z in-house alert restarted OK (pid 17994)
10:04:17Z in-house alert DOWN (...) - restarting
10:04:22Z in-house alert restarted OK (pid 30427)
```

Two DOWN/RESTART pairs in ~3 minutes looks exactly like a crash loop. It is
not. The tell is in the two startup banners:

```
10:01:37Z alert watcher starting, 12 session(s), max_age=120s rate_limit=600s
10:04:18Z alert watcher starting, 12 session(s), max_age=120s rate_limit=600s send_timeout=25s budget=120s min_gap=300s
```

The second banner carries **three config keys the first did not have**. And:

```
stat -c %y /root/inhouse_alert.py  ->  2026-12-02 10:02:33
```

The mtime sits **between** the two banners. So the sequence is
**edit at 10:02:33 -> watchdog restarts at 10:04:22 -> new version boots with
new keys**. The "DOWN" events are the restart picking up a changed file, not
a process dying on its own.

**Rule:** before calling a flap a crash loop, diff the startup banners across
restarts and check the script's mtime against them. Different banner = someone
changed the code. A genuine crash loop repeats a *byte-identical* banner.

Also worth checking: this alert watcher was in **DRY** mode throughout
(`DRY would notify …`, `0 held of 12`), so even a real flap here sends
nothing. Always establish whether the flapping service has side effects before
treating it as urgent.

## 3. Trap that fired while checking this — the `pgrep` self-match

`pgrep -f 'inhouse_alert.py'` returned **count=3** while only **one** process
existed. Resolving each pid individually showed why:

| pid | resolved cmdline |
|---|---|
| 11464 | `/usr/bin/bash -c trap '' 36 … inhouse_alert.py …` (my own wrapper) |
| 11490 | *(gone before it could be read — transient subshell)* |
| 30427 | `/root/bin/python3 /root/inhouse_alert.py --watch` **(the only real one)** |

A `/proc` scan matches **its own script text**. So a spawn *count* is never an
instance count. `count=3` was **INCONCLUSIVE**, not "three instances" — the
same trap already recorded in `DECIPHERING-PACKED-SETTINGS.md`.

**Refuted along the way:** the initial hypothesis that the watchdog's pattern
was too strict (missing a differently-launched process, causing duplicate
starts) is **REFUTED** — pid 30427's argv is byte-identical to the pattern
quoted in the DOWN message, and no duplicate exists.

## 4. State at capture (2026-12-02 ~10:05Z)

- `loop_watchdog.sh --status` -> **37/37 up, supervision gap: none**
- identity `r12s` / `SM-S721B` / SDK 37, one device on two transports
- one live `inhouse_alert` instance (pid 30427), DRY mode, 12 sessions watched

## Repro (read-only, signal-36 protected)

```sh
trap '' 36
for t in $(adb devices | awk 'NR>1 && $2=="device"{print $1}'); do
  printf '%-22s %s\n' "$t" "$(adb -s $t shell cat /proc/sys/kernel/random/boot_id | tr -d '\r')"
done
/root/loop_watchdog.sh --status 2>&1 | grep -E 'up, supervision|DOWN'
stat -c 'mtime=%y' /root/inhouse_alert.py
grep -E 'alert watcher starting' /tmp/inhouse_alert.log | tail -3
```
