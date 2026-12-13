# PureShell ELF and linker64 note (2026-12-13)

Purpose: correct the category error around "ELF shell" and explain why `linker64` appears in the process table.

## 1. Definitions

**VERIFIED / RECORDED**

- ELF is a binary container format (Executable and Linkable Format), part of the System V ABI tradition.
- It is not a programming language and not Linux-specific. Linux, Android, the BSDs, Solaris and others use ELF-family formats.
- The source language of our shell is C. The compiler produces an AArch64 ELF executable.
- `readelf -h files/root/bin/sh` proves the container claim: ELF64, AArch64, executable type, entry point, interpreter.

ELF holds:

- header: magic `\x7fELF`, class, endianness, machine, type, entry point;
- segments: what the loader maps, including `PT_LOAD`, `PT_INTERP`, `PT_DYNAMIC`, stack and relocation metadata;
- sections: `.text`, `.rodata`, `.data`, `.bss`, `.dynsym`, `.dynstr`, `.rela.dyn`, `.plt`, `.got`;
- symbols and relocations: names and fixups used by dynamic linking;
- `DT_NEEDED`: the list of shared libraries required at startup.

## 2. Why `linker64` appears

**VERIFIED**

Our built shell is dynamically linked and declares:

```text
PT_INTERP = /system/bin/linker64
```

Therefore, when the app calls `fork`/`exec` on the shell path, the kernel does not execute the app-private file directly. It runs the declared interpreter, `/system/bin/linker64`, which maps the ELF, resolves its dynamic dependencies, and jumps to `e_entry`.

That is why the device process table shows:

```text
linker64 /data/user/0/com.digivas.deepsync.pureshell/files/root/bin/sh -l
```

This is not a custom kernel trick and not a machine emulator. It is Android's documented dynamic-loader mechanism.

## 3. Why this works from app-private storage

**RECORDED**

Android SELinux prevents direct execution of files in `app_data_file` contexts. Explicitly invoking `linker64` works because `linker64` is in an executable system context and maps the app-private ELF as data. This is the same mechanism used by Termux. It is not an Android privilege escalation; it is the loader doing its documented job.

## 4. Licensing consequence

**VERIFIED**

The shell is dynamically linked against Android bionic (`libc.so`, with related runtime libraries). Seeing `libc.so` in `/proc/PID/maps` is expected and is **not** a GPL issue: bionic is Apache-2.0 with some BSD-licensed parts.

The precise claim is:

> No GPL userland libraries are bundled or mapped in the current runtime path.

It is **not** "no libraries are mapped" and is **not** "the shell is statically linked".

Re-check this whenever the userland changes.

## 5. APK wording

**VERIFIED**

`unzip -l app-debug.apk | grep 'lib/'` shows one native library in `lib/`:

```text
lib/arm64-v8a/libptyjni.so
```

`libptyjni.so` is an ELF shared object. Do not say "the APK contains exactly one ELF" without qualification; modern Android may also have ELF-wrapped `.oat`/`.vdex` artifacts outside `lib/`. `.dex` is not ELF.

Correct wording:

> One native ELF library in `lib/`, plus AArch64 ELF shells extracted from assets at runtime.

## 6. Canonical one-liner

> ELF is a binary container format (System V ABI), not a language and not Linux-specific. On Android, the kernel runs `/system/bin/linker64` as the interpreter for dynamically linked ELF binaries, which is why a `fork`/`exec` of our shell shows `linker64` as the process name.

## 7. Evidence commands

```sh
readelf -h /root/pureshell/app/src/main/assets/bin/sh
readelf -l /root/pureshell/app/src/main/assets/bin/sh | grep -i interp
unzip -l /root/pureshell/app/build/outputs/apk/debug/app-debug.apk | grep 'lib/'
adb shell run-as com.digivas.deepsync.pureshell cat /proc/$(adb shell pidof com.digivas.deepsync.pureshell | tr -d '\r')/maps 2>&1
```
