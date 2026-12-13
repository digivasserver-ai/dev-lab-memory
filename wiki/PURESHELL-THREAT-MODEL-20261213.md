# PureShell threat model & evidence integrity (2026-12-13)

Companion to `PURESHELL-PTY-FIX-20261212.md` (what was fixed) and
`DIGIVAS-UMBRELLA-PURESHELL-20261213.md` (where the product sits).
Scope: the installed app `com.digivas.deepsync.pureshell` on SM-S721B (r12s).

## 1. What was verified about the host

- The device is the physical phone, despite adb naming the transport `emulator-5554`:
  identical serial, `android_id 3d1632003650c65`, fingerprint, `ro.product.device=r12s`
  across transports (VERIFIED 2026-12-06, `wiki/TETHER-LINK-AND-ADB-RESTORE-20261206.md`).
  `service.adb.tcp.port=5555` is why the transport is named after a port range, not a VM.
- Native aarch64 on the real kernel `6.1.162-android14-11` (VERIFIED `getprop`, `/proc/version`
  read from the device side, not the proot).

## 2. Correct terminology - these are five different things

| term | what it actually is | used here? |
|---|---|---|
| QEMU | CPU/board **emulation** (translates instructions) | **no** |
| proot | userspace **ptrace** tracer that fakes syscall results (uid, paths, mounts) | **no** |
| ptrace | the kernel tracing mechanism proot is built on | **no** |
| chroot | changes the filesystem root; not a security boundary on its own | **no** |
| Android app sandbox | uid separation + SELinux domain + mount namespaces | **yes - this is the constraint** |

Mixing these up produces bad severity ratings: "runs in an emulator" (false),
"escapes root" (there is no root to escape), "uses ptrace" (false).

## 3. Architecture summary (accurate one-paragraph description, tightened)

The shell is a PTY-backed BusyBox process running inside the app sandbox (`untrusted_app_34`)
on the real Android kernel - native aarch64, no QEMU/proot/ptrace/chroot. It is reached over an
adb transport whose label is `emulator-5554` (a labeling artifact of the transport, not a
property of the shell; the device was verified as physical). It is not a **machine/OS**
emulator, container or VM; the only "emulator" in the stack is the ANSI/VT terminal emulator in
`TerminalEmulator.kt`, which is a display layer.

One-liner: *PTY-backed BusyBox shell in the app sandbox on the real kernel, reached over an adb
transport labeled `emulator-5554` - not an emulated machine, container or VM (the terminal
emulator is display-only).*

## 4. Layer separation - display risk is not execution risk

| layer | surface | risk | evidence |
|---|---|---|---|
| execution | busybox + kernel sandbox | bounded by the sandbox; no root path | VERIFIED uid 10624, `untrusted_app_34`, no `su` |
| display | `TerminalEmulator.kt` parsing ANSI/VT from untrusted output | low-moderate: Kotlin is memory-safe, so parser bugs are logic/DoS. OSC payloads are buffered and **ignored** - no OSC 52 clipboard write, no title change, no hyperlink action | VERIFIED in code: `osc()` appends to a 512-byte buffer only |
| native | `ptyjni.c` (281 lines C) | the only memory-unsafe code; small and audited | VERIFIED |
| network | `ApiServer` | **highest** - see §5 | VERIFIED in code |
| privilege (future) | Shizuku shell bridge / Dhizuku delegation | would become the highest if added | not implemented |

## 5. Finding: the API server is the real expanded surface

`ApiServer.kt`: `ServerSocket(port)` binds the **wildcard address** (not loopback), default
port **8399**, and `tokenOk = if (token.isNullOrBlank()) true` - with the token defaulting to
**empty** (`SettingsActivity.kt` reads `api_token` default `""`). When the sync service runs
with defaults, any host on the same network can call `/tool/<name>`
(`savepoint`, `memory_sync`, `github_sync`, `gitlab_sync`, `endpoint_sync`) unauthenticated.

Ranked honestly: this outweighs the terminal parser, and a future Shizuku/Dhizuku bridge
behind the same socket would outweigh everything else in the app.

## 6. What this work is NOT

- **Not a new finding** for anyone who knows Android + PTYs + BusyBox: the architecture is
  the expected one, and the value here is the defect record and the proof method, not novelty.
- **It does not by itself prove safety or danger.** "No proot" is not "secure"; the sandbox is
  the same one every app gets. The only security-relevant deltas measured are: true identity
  reporting (no faked uid 0), native syscall performance, and the API-server finding above.

## 7. Claims that are safe to make vs not

SAFE (square with §1-§4): "runs directly on the Android kernel", "no proot/ptrace/QEMU/chroot",
"same app sandbox as any Android app", "cannot obtain root", "reports true identity".

NOT SAFE: "more secure than proot" (proot was never a security boundary), "isolated from the
app" (the shell IS the app), "safe to run untrusted code in", "sandboxed shell".

## 8. Fixes implied

1. Bind loopback when no token is configured; allow the wildcard only with a token set.
   **APPLIED in code 2026-12-13** (`ApiServer.start()`: `ServerSocket(port, 50, bindAddr)` with
   `bindAddr = 127.0.0.1` when the token is blank), built and installed (build rc 0, install
   Success). Runtime verification is still owed: on this launch the API server did not start
   from MainActivity, and port 8399 was already held by another lab service
   (`0100007F:20CF`, uid 10386 = Termux, i.e. `endpoint_sync`) - a port collision worth
   resolving if both are meant to run.
2. Never treat an empty token as authenticated (the loopback bind now bounds it; a stricter
   form would refuse empty-token requests from non-loopback peers outright).
3. Keep the terminal parser side-effect-free (already true - do not regress it by adding OSC 52).
