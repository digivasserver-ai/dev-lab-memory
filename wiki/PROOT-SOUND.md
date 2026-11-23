# PROOT SOUND — the only real audio path on this phone (VERIFIED 2026-11-23)

**Problem:** any program that opens ALSA's `default` PCM inside this proot prints

```
ALSA lib confmisc.c:855:(parse_card) [error.core] cannot find card '0'
ALSA lib conf.c:5214:(_snd_config_evaluate) [error.core] function snd_func_card_id returned error: No such file or directory
ALSA lib confmisc.c:1342:(snd_func_refer) [error.core] error evaluating name
ALSA lib pcm.c:2722:(snd_pcm_open_noupdate) [error.pcm] Unknown PCM dmix:0,0
```

**Cause:** a proot on Android has **no sound card**. `/dev/snd` is Permission
denied to our uid; Android audio goes through AudioFlinger/AAudio, never ALSA.
There is no hardware route to fix — the sound must come from Android's own API.

**Fix:** run Termux's PulseAudio with `module-aaudio-sink` and bridge the proot
to it over the shared loopback. Done 2026-11-23, supervised, boot-persistent.

---

## 1. Who was actually printing it

Not a service, not an emulator. **OpenCode's own attention chime.**

`/root/.config/opencode/cli.json`:

```json
"attention": { "notifications": true, "sound": true, "volume": 0.2 }
```

The binary carries a real audio engine (`AudioContext`, `AudioBufferSourceNode`,
`audioCreateStream`, `audioEngines`, `audioGetCaptureDeviceCount`). On every
attention event it enumerates ALSA devices; with no card present each candidate
dies, which is why the message widens from `default` to `dmix:0` to `dmix:0,0`
to `cannot find card '0'`.

VERIFIED: `opencode` was **the only process on the system with `libasound`
mapped** (`/proc/<pid>/maps` sweep over every pid). No emulator, no player.

Setting `"sound": false` silences it instantly and is the correct emergency
lever. It is currently **`true` again**, because the chime now works and serves
as the end-to-end acceptance test.

## 2. The architecture

```
ALSA app in proot
  -> /etc/asound.conf            pcm.!default { type pulse }
  -> libasound_module_pcm_pulse.so   (alsa-plugins-pulse 1.2.12-1.17)
  -> libpulse client, PULSE_SERVER=127.0.0.1   (shared loopback, port 4713)
  -> PulseAudio 17.0-dirty running in Termux
  -> module-aaudio-sink
  -> Android AAudio -> speaker
```

`PULSE_SERVER=127.0.0.1` was **already** exported by
`/etc/profile.d/termux-profile.sh:18` before this work. The client half existed;
the server half had simply never been started. Do not re-derive that.

## 3. Files changed

| path | change |
|---|---|
| `/etc/asound.conf` | NEW — `pcm.!default`/`ctl.!default` → `type pulse` |
| `/root/.config/pulse/client.conf` | NEW — `enable-shm = no`, `autospawn = no`, `default-server = 127.0.0.1` |
| `/root/bin/pulse_start.sh` | NEW — supervised launcher, foreground, idempotent |
| `/root/loop_watchdog.sh` | +1 SVC_TABLE entry `pulseaudio sound` (now **32** services) |
| `~/.termux/boot/05-pulseaudio` | NEW — OS-boot start, idempotent, non-blocking |
| `$PREFIX/etc/pulse/default.pa` | TCP module enabled + aaudio sink selected; backup `.bak-20261123-sound`. **Not used at runtime** — see DEFECT-A |
| `/root/.config/opencode/cli.json` | `attention.sound` false → true (chime is the acceptance test) |
| proot packages | `alsa-plugins-pulse` (+ pipewire, pulseaudio-utils pulled in; inert without a server) |

## 4. Verification (all VERIFIED 2026-11-23)

```bash
# before: rc -2   after: rc 0
python3 -c "import ctypes;l=ctypes.CDLL('libasound.so.2');p=ctypes.c_void_p();print(l.snd_pcm_open(ctypes.byref(p),b'default',0,0))"

paplay /tmp/opencode/tone.wav                       # rc=0, 790 ms for a 600 ms tone
$PREFIX/bin/pactl list short sinks                  # AAudio_sink  module-aaudio-sink.c  s16le 2ch 48000Hz
/root/loop_watchdog.sh --status                     # 32/32 up, supervision gap: none
```

**Strongest evidence — the sink actually consumes audio.** Polled during playback:

```
0  AAudio_sink  module-aaudio-sink.c  s16le 2ch 48000Hz  RUNNING   ← during paplay
0  AAudio_sink  module-aaudio-sink.c  s16le 2ch 48000Hz  IDLE      ← after
```

A null sink would also return rc 0, so `RUNNING` on an `aaudio-sink` is the
proof that matters. **Audibility itself is UNVERIFIED** — no instrument here can
confirm sound left the speaker, and the owner has not yet reported hearing it.
The chime (`attention.sound: true`) is the human acceptance test; until it is
heard, treat "audio works" as *the stack is correct*, not *sound was heard*.

The supervised daemon (started by the watchdog, not by hand) re-passed all of
the above after restart.

## 5. DEFECTS found while building this

**DEFECT-A — the packaged `default.pa` wedges the daemon.** With the full
config chain (`module-jackdbus-detect`, `module-always-sink`,
`module-suspend-on-idle`, …) PulseAudio started, loaded `AAudio_sink`, reported
"Daemon startup successful" — then **stopped accepting TCP** while every thread
sat in `S` (6 threads, 0 in `D`). `pactl` hung; the port went closed.
**Fix:** a minimal `-n` config with exactly three modules
(`native-protocol-unix`, `native-protocol-tcp`, `aaudio-sink`). Do not restore
the default.pa chain without re-testing `paplay` end to end.

**DEFECT-B — a stale pid file blocks every start.** `pa_pid_file_create() failed`
/ "Assuming it is and the daemon is already running" pointed at pid 1143, long
dead, left in `$PREFIX/tmp/pulse-dZUjE2BPDTDP/pid` from 2026-10-26.
**Fix:** remove `pid` and `native` from the runtime dir before starting.

**DEFECT-C — `pkill -f` self-match, again (lab DEFECT-13).**
`pkill -9 -f "pulseaudio -n -D"` matched the operator shell's own argv and
killed the shell (exit 137), taking the daemon with it.
**Fix:** kill by explicit pid, or scan `/proc/*/cmdline` for a `^<binary>` prefix
— which is what `pulse_start.sh` now does.

**DEFECT-D — never truncate a live daemon's log.** `: > $LOG` on the running
daemon's log destroyed the evidence needed to diagnose DEFECT-A. Rotate by
starting a new file, not by truncating the open one.

## 6. Prior attempt (RECORDED, do not repeat blindly)

`SESSION_INDEX.md` shows 2026-10-03 14:34Z:
`sed -i 's/module-sles-sink/module-aaudio-sink/g' $PREFIX/etc/pulse/default.pa`.
Termux's `~/.config/pulse/` still holds a cookie, `default-sink`,
`default-source` and `device-volumes.simple` dated **2026-10-26 09:20** — proof
PulseAudio ran with a live sink then. A package update later restored
`default.pa` and the change was lost. The proot kept a stale runtime symlink
(`pulse-HFzwdlFvo2P9`) pointing at a different directory than the server's
(`pulse-dZUjE2BPDTDP`), and **no cookie** — hence `auth-anonymous=1` on a
loopback-only listener rather than cookie auth.

## 7. Fallback ladder

1. `module-aaudio-sink` — **in use**, correct for Android 17.
2. `module-sles-sink` — OpenSL ES, present, older.
3. `module-null-sink` — no sound, but a working graph that kills every error.
   Verified working end to end (`paplay` rc 0, ALSA rc 0) as stage A of this build.
4. Last resort: `app_process` + `AudioTrack`, the mirror of the `MicIn` capture
   already proven in Gemini Live.

**Known limit:** audio *output* works from a backgrounded app; microphone
*capture* does not (Android 11+ while-in-use restriction). A sink is expected to
work, a source may not. Gemini Live's mic path is unaffected — it runs as shell
uid via `app_process`, never through ALSA.

## 8. Re-verify in one pass

```bash
/root/loop_watchdog.sh --status | tail -3
$PREFIX/bin/pactl list short sinks
paplay /tmp/opencode/tone.wav && echo AUDIO_OK
```

If `paplay` hangs rather than errors, suspect DEFECT-A (wrong config) or a dead
daemon holding a stale pid (DEFECT-B) — not a missing sound card.
