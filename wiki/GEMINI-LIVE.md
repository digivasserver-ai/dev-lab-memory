# Gemini Live — Android screen + mic → Gemini Live (text out)

**Built**: 2026-11-18 (RECORDED, user-reported build) · **Verified**: capture + WS loop + watchdog (2026-11-18) · **Status**: runnable, blocked only on a Gemini API key

## Purpose
Stream the Android screen (scrcpy raw H.264 → ffmpeg → JPEG @ N fps) plus the phone microphone (PCM16 16 kHz via `app_process` MicIn as shell uid) to the Gemini Live API (`BidiGenerateContent`), printing model text to stdout. No app install, no permission grant, no root: shell-privileged capture (same route scrcpy uses) + a 2 KB dex run via `app_process` as shell uid (shell holds RECORD_AUDIO).

## Location
`/root/gemini_live/` — `gemini_live.py` (async pipeline), `gemini-live.sh` (entry point, venv `/root/venvs/live` with `websockets`), `android/MicIn.java` + `build_mic.sh`, `selftest_ws.py` (local mock), `scrcpy-server.jar` (pushed to `/data/local/tmp/scrcpy-server-live.jar`).

**Public repo**: https://github.com/digivasserver-ai/screen-mic-live (public, generic naming; source only; binaries excluded via `.gitignore`).

## Usage
- Verify capture (no key): `/root/gemini_live/gemini-live.sh --dump 10` → `/tmp/gemini_live_dump` (frames + audio.pcm).
- Live (needs key): create `/root/.config/gemini/api_key` (mode 600) **outside** this session (do not type the key into chat), then `/root/gemini_live/gemini-live.sh`. Default model `gemini-live-2.5-flash-preview` (text output); fallback `--model gemini-2.0-flash-live-001`. `--max-seconds N` for bounded runs.
- Mock test: `python selftest_ws.py &` then `GEMINI_API_KEY=dummy gemini-live.sh --ws-url ws://127.0.0.1:8765/ --max-seconds 8`.

## Verified (2026-11-18)
- Dump: 7 frames (720×1562 JPEG, valid `ffd8`, ~58–73 KB each) + 256000 bytes PCM = exactly 8.0 s @ 16 kHz mono PCM16. RMS 6367 / peak 31074 live audio (no permission grant; Termux:API RECORD_AUDIO is granted=false and not used).
- WS loop against local mock: audio + video chunks flow, text received, clean exit (no “Event loop is closed” warning after `wait()` fix).
- Watchdog auto-restarts dead scrcpy/ffmpeg/mic; heartbeat written to `/tmp/gemini_live.status` (video/mic up/down, queue depths) every 5 s.
- Auto-reconnect + stale-frame dropping + `goAway` handling in `_gemini_loop`.

## Hard boundaries
- **Do not reuse** the `AIza…` key in `/root/.config/secrets/spazaone-flutter-env.env` — it belongs to another project (billing/API enablement).
- Key must be created outside the AI session (would persist in `opencode.db`); store at `/root/.config/gemini/api_key`, mode 600, never logged.
- Bandwidth at defaults: ~90 KB/frame @ 1 fps + 256 kbps mic.

## Sources
- scrcpy developer docs (raw stream protocol): https://raw.githubusercontent.com/Genymobile/scrcpy/master/doc/develop.md
- Gemini Live API WebSocket get-started: https://aistudio.google.com/docs/live-api/get-started-websocket
- Related RE: `wiki/GEMINI-OVERLAY-AND-OPENCLAW-RE.md` (Gemini overlay lives in Velvet; “Share screen with Live” chip is `exported=false` UI, not a callable API — this pipeline reuses the shell-privileged capture technique instead).
