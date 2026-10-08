# Reference repos cloned into the lab (Android RE)

**Owner doc for the `## 3b. Reference repos` table in MASTER_MAP.md.** That table is
generated from `REF_REPOS` in `/root/master_map_probe.py`, not hand-maintained — to add
or retire a repo, edit that list and run `/root/master_map.sh` (or say "master map").

## What is cloned

| repo | path | purpose |
|---|---|---|
| Awesome-Android-Reverse-Engineering | `/root/Awesome-Android-Reverse-Engineering` | docs-only curated list of Android RE training, tools, CTFs (upstream `user1342`) |

Cloned 2026-10-08 on user request ("add to root"). Docs-only, 23 files / 541K, MIT
(James Stevenson), branch `main`, HEAD `0ade43d`. Contents: training (courses, videos,
books), static tools (MobSF, QARK, Quark, AndroBugs, Dexcalibur), dynamic (Frida,
Objection, Drozer, Burp, `binder-trace`, `jnitrace`), decompilers (JADX, Ghidra, Apktool,
radare2, JEB), malware analysis, case studies, CTFs (OWASP Uncrackable, Flare-On),
obfuscation (ProGuard/R8/DexGuard), firmware (binwalk, FirmWire).

- VERIFIED 2026-10-08 — `git -C /root/Awesome-Android-Reverse-Engineering log --oneline -1`
  → `0ade43d Update README.md`; `git status --porcelain` → empty (clean tree).
- Clone was made over **HTTPS**: this proot has no `ssh` binary and no `~/.ssh`, so the
  `git@github.com:...` form the user pasted cannot work here. Both remotes exist:
  `origin` = HTTPS (working), `ssh` = the SSH URL (present so the intent is recorded).
  VERIFIED 2026-10-08 — `ssh -T git@github.com` → `timeout: failed to run command 'ssh'`;
  `git ls-remote https://github.com/user1342/Awesome-Android-Reverse-Engineering.git HEAD`
  → `0ade43d...`.
- VERIFIED 2026-10-08 — nothing was modified locally: no local commits, tree clean, so
  `git pull origin main` stays conflict-free.

## Refresh

```bash
cd /root/Awesome-Android-Reverse-Engineering && git pull origin main
```

Regenerate the map afterwards if you want the new HEAD to show up in MASTER_MAP.md
(say "master map"). There is **no watcher** for this repo by design: it is a static
awesome-list, so it is deliberately NOT added to `loop_watchdog.sh`'s supervised set.

## Tool reality in this proot (read before promising an RE workflow)

The list is a menu of tools; this lab can only run some of them. State as of 2026-10-08:

| capability | state | evidence |
|---|---|---|
| Java 17 (needed by JADX, Apktool, dex2jar, Ghidra) | **present** | `java -version` → openjdk 17.0.20 (Termux JVM) |
| `aapt2` (ARM-native, the one native blocker solved earlier) | **present** | `/data/data/com.termux/files/usr/bin/aapt2`, `2.20-android-16.0.0_r4` |
| `jadx`, `apktool`, `radare2`, `ghidra`, `frida`, `objection`, `drozer`, `dex2jar` | **not installed** | `command -v` returned nothing for each |
| Python for scripting analysis | present | `/root/bin/python3` = uv CPython 3.10 shim (no system python) |

So: **an APK can be unpacked here** (unzip/`aapt2`/Termux JVM + a downloaded `apktool`
jar), but **dynamic instrumentation (Frida) runs on the phone, not in the proot** — the
device is already reachable via `/root/adb_main.sh`, so Frida-style work is a device-side
task, per AGENTS.md.

## Gap / opportunity

- The RE toolchain is **not** installed in this lab. The obvious next step is a
  `fetch_re_tools.sh` in the style of `/root/fetch_toolchain.sh` / `fetch_gradle.sh`
  (Termux-aarch64 compatible jars/binaries only, `trap '' 36`, atomic writes).
- `imjtool`, `jtrace`, `disarm`, `apk-dependency-graph` and the `user1342` own projects
  (AutoDroid, DroidDetective, DISintegrity, Obfu[DE]scate, Broken-Droid-Factory) are the
  entries most aligned with this lab's existing Android work.
