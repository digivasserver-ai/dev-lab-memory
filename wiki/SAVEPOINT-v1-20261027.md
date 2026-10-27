# DEV LAB SAVE POINT — v1.0 (2026-10-27)

**Lab:** openSUSE Tumbleweed proot on Samsung SM-S721B (r12s), Android 16, aarch64  
**Save Point ID:** SP-20261027-v1  
**Status:** Operational — Phase 1 complete, Phase 2 in progress (blocked: needs domain + cloud token), Both Tracks active

---

## 1. Environment Snapshot

| Component | Version/Detail |
|-----------|---------------|
| Host OS | openSUSE Tumbleweed 20261020 |
| Architecture | aarch64 (ARM64) |
| Kernel | Linux 6.17.0-PRoot-Distro |
| RAM / CPU | ~7 GB / 10 cores |
| LAN IP | 192.168.1.23 (wlan0) |
| Init | No systemd (manual service start) |
| Capabilities | All dropped (no CAP_NET_BIND_SERVICE, etc.) |
| Signal 36 | Active (SIGRTMIN+2) — `trap '' 36` required |
| Python | 3.10.21 (uv shim at `/root/bin/python3`) |
| Rust | 1.99.0 via rustup (targets: aarch64-unknown-linux-gnu) |
| Git | 2.56.0 |

---

## 2. Phase 1 — LAN Website + Email Server (COMPLETE)

### Website (Caddy v2.11.4)
| Item | Detail |
|------|--------|
| Binary | `/usr/bin/caddy` |
| Config | `/etc/caddy/Caddyfile` |
| Root | `/srv/www` |
| Ports | 80 (HTTP) + 443 (HTTPS, local TLS cert) |
| URL | `http://192.168.1.23` / `https://192.168.1.23` |
| Process | `caddy run --config /etc/caddy/Caddyfile` |

### Email (Python-based — Postfix/Dovecot cannot run in proot)
| Item | Detail |
|------|--------|
| SMTP | `/root/lanmail/smtp_server.py` → port 2525 |
| IMAP | `/root/lanmail/imap_server.py` → port 1143 |
| Mail user | `mailuser` / `Passw0rd!` |
| Maildir | `/home/mailuser/Maildir/{new,cur,tmp}` |
| Verified | SMTP send → IMAP read end-to-end |

### Restart command (after reboot):
```bash
trap '' 36
nohup caddy run --config /etc/caddy/Caddyfile >/tmp/caddy.log 2>&1 &
nohup python3 /root/lanmail/smtp_server.py >/tmp/smtp.log 2>&1 &
nohup python3 /root/lanmail/imap_server.py >/tmp/imap.log 2>&1 &
```

---

## 3. Web Development Toolbox

### Scripts (`/root/webdev/`, aliases in `/root/.bashrc`)

| Command | Purpose |
|---------|---------|
| `web-new <name> [template]` | Create project scaffold (`basic`, `blog`, `portfolio`, `landing`) |
| `web-deploy <name>` | Deploy project to `/srv/www` (live on LAN) |
| `web-serve [port] [dir]` | Local preview server (Python http.server) |
| `web-watch <name>` | Auto-deploy on file changes |
| `web-render.sh <src> <out>` | Basic static site renderer with `{{VAR}}` substitution |

### First project: `mysite`
- Path: `/root/webdev/projects/mysite/`
- Git-initialized, deployed to `/srv/www`
- Files: `index.html`, `pages/about.html`, `css/style.css`, `js/main.js`

---

## 4. Rust Tool: lab-sentinel (Service Monitor)

**Binary:** `/usr/local/bin/lab-sentinel` (521 KB, aarch64 release)  
**Source:** `/root/rust-tools/lab-sentinel/`  
**Linker workaround:** `RUSTFLAGS="-C link-arg=-fuse-ld=bfd"` (lld incompatible in proot)

| Feature | Implementation |
|---------|---------------|
| Health checks | TCP connect to ports 80, 2525, 1143 every 30s |
| Auto-restart | Spawns `caddy run`, `python3 smtp_server.py`, `python3 imap_server.py` if down |
| Signal 36 | `signal(SIGRTMIN+2, SIG_IGN)` in Rust |
| Atomic logs | Write to `.tmp` then `rename()` — no truncation on kill |
| No systemd | Plain `nohup` background process |
| Modes | `--check` (one-shot) or watch loop |

### Commands:
```bash
lab-sentinel --check
cat /tmp/lab-sentinel.log
trap '' 36
nohup lab-sentinel >/tmp/lab-sentinel-stdout.log 2>&1 &
```

---

## 5. Both Tracks: RenderScript + Rust Image Processing

### Track A: Android RenderScript APK Analysis
**Target Repo:** https://github.com/android/renderscript-samples (BasicRenderScript)

| Status | Detail |
|--------|--------|
| GitHub clone | ❌ BLOCKED — DNS cannot resolve github.com (network restriction in proot) |
| Local APK analysis | ✅ Working — analyzed `Unexpected-Keyboard-release.apk` with `/root/re_apk.sh` |
| APK tools available | `apktool`, `jadx`, `re_apk.sh` at `/root/` |
| Execution | ❌ Cannot run Android APKs inside openSUSE proot |
| Analysis | ✅ Can decompile/inspect APKs with `jadx` / `re_apk.sh` |
| Sample APK analyzed | `Unexpected-Keyboard-release.apk` (juloo.keyboard2 v2.1.0, arm64-v8a + others) |

### Track B: Rust Image Processing (lab-native)
**Project:** `/root/rust-tools/imgproc/` — BUILD COMPLETE

| Status | Detail |
|--------|--------|
| Binary | `/usr/local/bin/imgproc` (5.6 MB, aarch64 release) |
| Source | `/root/rust-tools/imgproc/` (Cargo.toml, src/main.rs) |
| Dependencies | `image` crate v0.25 |
| Build flags | `RUSTFLAGS="-C link-arg=-fuse-ld=bfd"` (lld incompatible in proot) |
| Tested | ✅ Resized 736×1299 JPEG → 400×300; 1080×1920 JPEG → 200×200 |
| Usage | `imgproc <input.jpg> <output.jpg> [width] [height]` |

---

## 6. Known Limitations & Debug Notes

| Issue | Impact | Workaround |
|-------|--------|------------|
| No systemd | `systemctl` doesn't work | `nohup` + manual process management |
| All capabilities dropped | Ports <1024 blocked, netlink blocked | Use high ports (2525, 1143); Caddy on 80 works as root |
| Signal 36 | ~10-15% of processes die (exit 164) | `trap '' 36` in shell; `SIG_IGN` in Rust/Python |
| Postfix/Dovecot | Cannot start in proot | Python SMTP/IMAP replacements |
| CGNAT / no public IPv4 | No direct inbound internet | Cloudflare Tunnel (Phase 2) |
| Port 25 blocked | No direct internet SMTP | VPS relay (Phase 3) |
| lld linker incompatible | Rust linking fails with `--fix-cortex-a53` | Use `ld.bfd` via `RUSTFLAGS` |
| `which` command missing | Some scripts fail | Use `command -v` or full paths |

---

## 7. Next Steps (Phase 2 / Phase 3)

1. **Phase 2 — Public website:** Buy custom domain (~$10–15/yr), set up Cloudflare Tunnel (`cloudflared`), point domain → tunnel → phone port 80
2. **Phase 3 — Internet email:** Add VPS relay (~$3–5/month) with public IP + PTR for SMTP inbound/outbound
3. **Complete RenderScript analysis:** Clone repo, decompile APK with `jadx`/`re_apk.sh`
4. **Complete Rust imgproc:** Write Cargo.toml + main.rs, build image resize tool
5. **External storage:** Move mailboxes to SD card (`/sdcard/`) for persistence

---

## 8. Files Created This Session

```
/usr/local/bin/lab-sentinel          # Rust service monitor binary
/root/rust-tools/lab-sentinel/       # Rust source (Cargo.toml, src/main.rs)
/root/lanmail/smtp_server.py         # Python SMTP server (port 2525)
/root/lanmail/imap_server.py         # Python IMAP server (port 1143)
/etc/caddy/Caddyfile                 # Caddy website config
/srv/www/                            # Live website root
/root/webdev/web-new.sh              # Project scaffold creator
/root/webdev/web-deploy.sh           # Deploy to live site
/root/webdev/web-serve.sh            # Local preview server
/root/webdev/web-watch.sh            # Auto-deploy watcher
/root/webdev/web-render.sh           # Basic static renderer
/root/webdev/projects/mysite/        # First website project
/root/.vimrc                         # Vim config for web dev
/root/.bashrc                        # Added web-* aliases
/dev-lab-memory/wiki/JOBCARD-LANMAIL-PHASE1.md  # Phase 1 jobcard
/usr/local/bin/imgproc               # Rust image resize tool (5.6 MB)
/root/rust-tools/imgproc/            # Rust imgproc source (Cargo.toml, src/main.rs)
/tmp/test_resized.jpg                # Test output (400x300)
/tmp/test2.jpg                       # Test output (200x200)
/dev-lab-memory/wiki/SAVEPOINT-v1-20261027.md  # This save point
```

---

**Save point v1.0 complete.** All systems operational on LAN. Both Rust tools built and tested. RenderScript GitHub clone blocked by DNS — local APK analysis working instead. Ready for Phase 2 when you are.