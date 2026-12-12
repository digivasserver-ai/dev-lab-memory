#!/usr/bin/env python3
"""camview - a live view / snapshot / record control page for the lab's D-Link DCS-930L.

WHY a proxy in front of the camera:
  the camera answers `Basic realm="DCS-930L"` on plain HTTP. Putting its URL directly in an
  <img> makes every browser pop a credential box and puts the password in the page. This
  server injects the Authorization header itself, so the browser only ever talks to loopback.

WHAT IT DOES
  GET  /                 -> the control page
  GET  /stream           -> proxied multipart/x-mixed-replace (the live view)
  GET  /mjpeg            -> clean per-part multipart MJPEG (VLC / mpv / ffmpeg friendly)
  GET  /snap             -> proxied single JPEG
  POST /record/start     -> begin recording (mode: raw|frames)
  POST /record/stop      -> stop, return the file's size
  GET  /status           -> recording state, bytes, seconds, filename
  GET  /recordings       -> list of saved recordings with sizes + links
  GET  /r/<name>         -> download a saved recording or frame
  POST /convert          -> ffmpeg-remux the newest .mjpg to .mp4 (ffmpeg is present here)

Stdlib only. Loopback by default (the proot shares the phone's loopback, so Chrome on the
phone can open it too at 127.0.0.1:PORT).
"""
import base64
import csv
import http.server
import json
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.request
import uuid

# Required, never hardcoded: the camera is on DHCP and its IP moves. An empty value
# silently builds "http:///image.jpg", which fails in a way that looks like an
# unreachable camera instead of an unconfigured relay. Fail loudly instead.
CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

def _load_config():
    """The camera's address is volatile: it is on DHCP, it moved from eth0 to wlan0 and
    back inside one day, and every move silently broke this relay. Store it in a file the
    page can rewrite at runtime instead of pinning it in code or in a start-time env var."""
    try:
        with open(CONFIG_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def _save_config(cfg):
    tmp = CONFIG_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
    os.replace(tmp, CONFIG_FILE)

def camera_host():
    """config file wins, then the env var, then nothing - and 'nothing' is an error the
    caller must report, never a silent empty host."""
    host = _load_config().get("host") or os.environ.get("CAM_HOST", "")
    return host.strip().rstrip("/")

def _probe_host(host, port=80, timeout=2.5):
    """One targeted TCP connect to a host we already know, nothing wider.

    Safe under the Urovo rule: a ping sweep makes devices appear and cost a reboot, but a
    single connect to one address is a known-host check. A success also fills the kernel's
    ARP table, so the next discovery pass finds the camera's MAC by itself.
    """
    h = (host or "").split("://")[-1].split("/")[0].split(":")[0]
    if not h:
        return False
    try:
        with socket.create_connection((h, port), timeout=timeout):
            return True
    except Exception:
        return False


def _require_camera():
    """Fail fast and named in auto mode -- but never on absence of ARP evidence alone.

    /proc/net/arp lists only hosts this phone has ALREADY spoken to since they came up, so
    an empty table is a missing measurement, not a dead camera (F-012: empty is
    INCONCLUSIVE). The 2026-12-12 outage read as "camera is down" was exactly this: a
    freshly restarted relay had a cold cache, so the guard raised while the configured host
    was answering in 0.168 s. Before failing, probe the configured host once; a success
    also primes ARP so discovery goes green on the next pass.
    """
    if _load_config().get("mode") != "auto":
        return
    ip, err = discover_camera()
    if ip:
        return
    host = camera_host()
    if host and _probe_host(host):
        return
    if host:
        raise RuntimeError("camera not reachable (%s; configured host %s did not answer on "
                           "port 80)" % (err or "no ARP entry", host))
    raise RuntimeError("camera not found (%s) - it appears in ARP only after it has "
                      "talked to this phone since coming up" % (err or "unknown"))


# --- discovery -----------------------------------------------------------------
# The camera moved wlan0(.73) -> gone -> eth0(.179) -> gone again inside one day, and it
# is on DHCP at every stop. A pinned address cannot follow that. Reading /proc/net/arp is
# a pure read: no packets leave the device, so it is safe under the rule that a ping sweep
# reboots the Urovo (see the session record). The ARP table only lists hosts the phone has
# already spoken to, so this is a known-hosts lookup, not a scan.

ADB = "/root/adb_main.sh"
DISCOVER_TTL = 15.0
_cache = {"at": 0.0, "ip": None, "mac": None, "err": ""}

def discover_camera(mac=None, force=False):
    """Return the camera's current IP from the device's ARP table, or None.

    Cached for DISCOVER_TTL seconds because every adb round trip is ~155 ms.
    """
    mac = (mac or _load_config().get("mac") or "").strip().lower()
    now = time.time()
    with _cache["lock"]:
        fresh = (now - _cache["at"]) < DISCOVER_TTL and _cache["mac"] == mac
        if fresh and not force:
            return _cache["ip"], _cache["err"]
    ip, err = None, ""
    try:
        out = subprocess.run(["timeout", "8", ADB, "shell", "cat /proc/net/arp"],
                             capture_output=True, text=True, timeout=10).stdout
        for line in out.splitlines():
            parts = line.split()
            if len(parts) < 4:
                continue
            cand_ip, hw = parts[0], parts[3].lower()
            if hw == "00:00:00:00:00:00":
                continue
            if mac and mac not in hw:
                continue
            ip = cand_ip
            break
        if ip is None and mac:
            err = "no ARP entry for %s - the camera is not talking to this phone" % mac
    except Exception as e:
        err = "%s: %s" % (type(e).__name__, e)
    with _cache["lock"]:
        _cache.update(at=now, ip=ip, mac=mac, err=err)
    return ip, err

_cache["lock"] = threading.Lock()

# --- player-connection accounting ------------------------------------------------
# The relay used to log nothing (log_message is silenced to keep spawn count low), so a
# player that failed to connect and a player that connected and gave up looked identical.
# These counters make an attempt VISIBLE: route, client, user agent, bytes served, last
# error. Read them at /status -> "players". They are the difference between "VLC never
# reached the relay" and "VLC reached it and then rejected the stream".
PLAYERS = {"lock": threading.Lock(), "stream_reqs": 0, "stream_active": 0, "stream_bytes": 0,
           "mjpeg_reqs": 0, "mjpeg_active": 0, "mjpeg_bytes": 0,
           "last_ua": "", "last_route": "", "last_at": 0.0, "last_client": "", "last_err": ""}


def _player_open(route, handler):
    with PLAYERS["lock"]:
        PLAYERS["%s_reqs" % route] += 1
        PLAYERS["%s_active" % route] += 1
        PLAYERS["last_ua"] = (handler.headers.get("User-Agent", "") or "")[:90]
        PLAYERS["last_route"] = route
        PLAYERS["last_client"] = handler.client_address[0] if handler.client_address else ""
        PLAYERS["last_at"] = time.time()


def _player_err(route, msg):
    with PLAYERS["lock"]:
        PLAYERS["last_err"] = "%s: %s" % (route, msg)


def _player_close(route, nbytes):
    with PLAYERS["lock"]:
        PLAYERS["%s_active" % route] = max(0, PLAYERS["%s_active" % route] - 1)
        PLAYERS["%s_bytes" % route] += nbytes


def players_snapshot():
    with PLAYERS["lock"]:
        return {k: v for k, v in PLAYERS.items() if k != "lock"}


def camera_base_url():
    cfg = _load_config()
    manual = (cfg.get("host") or os.environ.get("CAM_HOST", "")).strip().rstrip("/")
    if cfg.get("mode") == "auto":
        ip, err = discover_camera()
        if ip:
            return "http://%s" % ip
        if manual:
            return "http://%s" % manual
        raise RuntimeError("auto-discovery found no camera (%s)" % (err or "unknown"))
    if not manual:
        raise RuntimeError("CAM_HOST is not set - set it on the page's host field, or "
                           "CAM_HOST=<ip> when starting the relay")
    return "http://%s" % manual
CAM_USER = os.environ.get("CAM_USER", "admin")
CAM_PASS = os.environ.get("CAM_PASS", "")
PORT = int(os.environ.get("CAMVIEW_PORT", "8788"))
BIND = os.environ.get("CAMVIEW_BIND", "127.0.0.1")
OUT = os.environ.get("CAMVIEW_OUT", "/root/camview/recordings")
PAGE = os.environ.get("CAMVIEW_PAGE", "/root/camview/index.html")

AUTH = "Basic " + base64.b64encode(("%s:%s" % (CAM_USER, CAM_PASS)).encode()).decode()

# ---------------------------------------------------------------- camera fetch
def cam_get(path, timeout=20, stream=False):
    """Fetch from the camera with the credential injected. Returns (headers, body-or-file)."""
    req = urllib.request.Request("%s%s" % (camera_base_url(), path))
    req.add_header("Authorization", AUTH)
    if stream:
        return urllib.request.urlopen(req, timeout=timeout)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return dict(r.headers), r.read()


# ---------------------------------------------------------------- recorder
class Recorder:
    """Records the camera's multipart stream to disk.

    mode=raw    : the multipart bytes exactly as served -> .mjpg (plays in VLC/mpv)
    mode=frames : each JPEG boundary saved as its own file -> a frame sequence
    """

    def __init__(self):
        self.lock = threading.Lock()
        self.active = False
        self.mode = "raw"
        self.filename = ""
        self.bytes = 0
        self.t0 = 0.0
        self.frames = 0
        self.error = ""
        self.thread = None

    def state(self):
        with self.lock:
            return {"active": self.active, "mode": self.mode, "file": self.filename,
                    "bytes": self.bytes, "seconds": round(time.time() - self.t0, 1)
                    if self.active else 0.0, "frames": self.frames, "error": self.error}

    def start(self, mode):
        if self.active:
            return {"ok": False, "why": "already recording"}
        self.active, self.mode, self.error = True, mode, ""
        self.bytes, self.frames, self.t0 = 0, 0, time.time()
        self.thread = None
        stamp = time.strftime("%Y%m%d_%H%M%S", time.gmtime())
        if mode == "frames":
            self.filename = "%s_%s" % (stamp, uuid.uuid4().hex[:6])
            os.makedirs(os.path.join(OUT, self.filename), exist_ok=True)
        else:
            self.filename = "cam_%s.mjpg" % stamp
        threading.Thread(target=self._run, daemon=True).start()
        return {"ok": True, "file": self.filename, "mode": mode}

    def _run(self):
        self.thread = threading.current_thread()
        try:
            resp = cam_get("/mjpeg.cgi", timeout=30, stream=True)
            buf = b""
            if self.mode == "frames":
                target = os.path.join(OUT, self.filename)
                while self.active:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    buf += chunk
                    # split on JPEG SOI..EOJ, one file per frame
                    while True:
                        s, e = buf.find(b"\xff\xd8\xff"), buf.find(b"\xff\xd9", s + 3) if s >= 0 else -1
                        if s < 0 or e < 0:
                            break
                        frame = buf[s:e + 2]
                        with open(os.path.join(target, "f%06d.jpg" % self.frames), "wb") as f:
                            f.write(frame)
                        self.frames += 1
                        self.bytes += len(frame)
                        buf = buf[e + 2:]
            else:
                self.thread = threading.current_thread()
                with open(os.path.join(OUT, self.filename), "wb") as f:
                    while self.active:
                        chunk = resp.read(65536)
                        if not chunk:
                            break
                        f.write(chunk)
                        self.bytes += len(chunk)
                        self.frames += chunk.count(b"\xff\xd8\xff")
            resp.close()
        except Exception as e:                      # a camera blip must not crash the server
            with self.lock:
                self.error = "%s: %s" % (type(e).__name__, e)
        finally:
            with self.lock:
                self.active = False

    def stop(self):
        with self.lock:
            was, self.active = self.active, False
            th = self.thread
        # The writer keeps flushing the chunk in flight after the flag flips, so the byte
        # count read immediately after stop() is a LOWER BOUND (observed: 851,968 reported
        # vs 917,504 on disk). Wait for the thread to drain, then report the final figure.
        if th is not None:
            th.join(timeout=5)
        with self.lock:
            return {"ok": True, "was_recording": was, "file": self.filename,
                    "bytes": self.bytes, "frames": self.frames}


REC = Recorder()


# ---------------------------------------------------------------- handler
class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):        # keep the log quiet; spawn count is what signal 36 kills
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _html(self, text, code=200):
        body = text.encode() if isinstance(text, str) else text
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path, ctype):
        try:
            with open(path, "rb") as f:
                body = f.read()
        except OSError:
            return self._json({"ok": False, "why": "not found"}, 404)
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # ---- the live stream: stream straight through, no buffering
    def _stream(self):
        _player_open("stream", self)
        sent, resp = 0, None
        try:
            # In auto mode a camera that is not in ARP is a fast, named 502 rather than a
            # request that hangs on the connect timeout while the page shows a spinner.
            try:
                cfg = _load_config()
                if cfg.get("mode") == "auto":
                    ip, err = discover_camera()
                    if not ip:
                        _player_err("stream", "camera not found")
                        return self._json({"ok": False, "why": "camera not found",
                                           "detail": err,
                                           "hint": "it appears in ARP only after it has "
                                                   "talked to this phone since coming up"},
                                          502)
                resp = cam_get("/mjpeg.cgi", timeout=30, stream=True)
            except Exception as e:
                _player_err("stream", "%s: %s" % (type(e).__name__, e))
                return self._json({"ok": False, "why": "camera unreachable at %r: %s"
                                   % (camera_host() or "<unset>", e)}, 502)
            self.send_response(200)
            self.send_header("Content-Type", resp.headers.get("Content-Type",
                                  "multipart/x-mixed-replace; boundary=--video boundary--"))
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
            self.send_header("Connection", "close")
            self.end_headers()
            while True:
                c = resp.read(65536)
                if not c:
                    break
                self.wfile.write(c)
                sent += len(c)
        except (BrokenPipeError, ConnectionResetError) as e:
            _player_err("stream", type(e).__name__)
        except Exception as e:
            _player_err("stream", "%s: %s" % (type(e).__name__, e))
        finally:
            _player_close("stream", sent)
            try: resp.close()
            except Exception: pass

    def _mjpeg(self):
        """Re-multiplex the camera's multipart MJPEG with a CLEAN boundary.

        The camera's own header is `multipart/x-mixed-replace;boundary=--video boundary--`
        -- an UNQUOTED boundary containing spaces. Browsers scan for JPEG SOI markers so the
        page's <img> works, but a demuxer parses the boundary parameter only up to the first
        space (`--video`), never matches the real separator, and reports "Invalid data found"
        (measured: ffprobe -f mpjpeg on /stream). Re-emitting each JPEG with a per-part
        Content-Length and a boundary without spaces is what VLC/mpv/ffmpeg expect from an
        IP camera.
        """
        _player_open("mjpeg", self)
        sent, resp = 0, None
        try:
            try:
                _require_camera()
                resp = cam_get("/mjpeg.cgi", timeout=30, stream=True)
            except Exception as e:
                _player_err("mjpeg", "%s: %s" % (type(e).__name__, e))
                return self._json({"ok": False, "why": "camera unreachable: %s" % e}, 502)
            boundary = "frameboundary"
            self.send_response(200)
            self.send_header("Content-Type",
                             "multipart/x-mixed-replace; boundary=%s" % boundary)
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
            self.send_header("Connection", "close")
            self.end_headers()
            buf = b""
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                buf += chunk
                while True:
                    s = buf.find(b"\xff\xd8\xff")
                    if s < 0:
                        buf = buf[-2:]          # an SOI can straddle a chunk edge
                        break
                    e = buf.find(b"\xff\xd9", s + 3)
                    if e < 0:
                        buf = buf[s:]           # keep the partial frame
                        break
                    frame = buf[s:e + 2]
                    buf = buf[e + 2:]
                    self.wfile.write(b"--" + boundary.encode() + b"\r\n"
                                     b"Content-Type: image/jpeg\r\n"
                                     b"Content-Length: " + str(len(frame)).encode() +
                                     b"\r\n\r\n" + frame + b"\r\n")
                    sent += len(frame)
        except (BrokenPipeError, ConnectionResetError) as e:
            _player_err("mjpeg", type(e).__name__)
        except Exception as e:
            _player_err("mjpeg", "%s: %s" % (type(e).__name__, e))
        finally:
            _player_close("mjpeg", sent)
            try: resp.close()
            except Exception: pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        raw = self.rfile.read(n) if n else b"{}"
        try:
            data = json.loads(raw or b"{}")
        except Exception:
            data = {}
        p = self.path.split("?")[0]
        if p == "/record/start":
            return self._json(REC.start(data.get("mode", "raw")))
        if p == "/record/stop":
            return self._json(REC.stop())
        if p == "/snap":
            # save a copy server-side with a timestamp, and hand the browser a download
            try:
                _require_camera()
                _, body = cam_get("/image.jpg", timeout=25)
                name = "snap_%s.jpg" % time.strftime("%Y%m%d_%H%M%S", time.gmtime())
                os.makedirs(OUT, exist_ok=True)
                with open(os.path.join(OUT, name), "wb") as f:
                    f.write(body)
                return self._json({"ok": True, "file": name, "bytes": len(body),
                                   "sha": __import__("hashlib").sha256(body).hexdigest()[:16]})
            except Exception as e:
                return self._json({"ok": False, "why": str(e)}, 502)
        if p == "/config":
            host = (data.get("host") or "").strip().rstrip("/")
            if not host:
                return self._json({"ok": False, "why": "host is empty"}, 400)
            cfg = _load_config()
            cfg["host"] = host
            if "mode" in data:
                cfg["mode"] = data["mode"]
            if "mac" in data:
                cfg["mac"] = data["mac"]
            try:
                _save_config(cfg)
            except Exception as e:
                return self._json({"ok": False, "why": str(e)}, 500)
            return self._json({"ok": True, "host": camera_host()})
        if p == "/convert":
            # ffmpeg remux of the newest .mjpg -> .mp4 (playable anywhere)
            import subprocess
            files = [f for f in os.listdir(OUT) if f.endswith(".mjpg")] if os.path.isdir(OUT) else []
            if not files:
                return self._json({"ok": False, "why": "no .mjpg recording to convert"}, 404)
            newest = max(files, key=lambda f: os.path.getmtime(os.path.join(OUT, f)))
            src = os.path.join(OUT, newest)
            dst = src[:-5] + ".mp4"
            try:
                r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src,
                                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", dst],
                                   capture_output=True, text=True, timeout=180)
                if r.returncode != 0:
                    return self._json({"ok": False, "why": r.stderr[-300:]}, 500)
                return self._json({"ok": True, "src": newest, "mp4": os.path.basename(dst),
                                   "bytes": os.path.getsize(dst)})
            except Exception as e:
                return self._json({"ok": False, "why": str(e)}, 500)
        return self._json({"ok": False, "why": "unknown endpoint"}, 404)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p in ("/", "/index.html"):
            return self._html(open(PAGE, encoding="utf-8").read())
        if p == "/stream":
            return self._stream()
        if p == "/mjpeg":
            return self._mjpeg()
        if p == "/snap":
            try:
                _require_camera()
                _, body = cam_get("/image.jpg", timeout=25)
                self.send_response(200)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
            except Exception as e:
                return self._json({"ok": False, "why": str(e)}, 502)
            return
        if p == "/status":
            # Documented in the module docstring since the first build and polled once a
            # second by the page's tick(), but the route was never wired: the page got a
            # 404 body, s.bytes was undefined, undefined.toLocaleString() threw, and the
            # recorder panel could never notice a stop. Recorder.state() already returns
            # exactly the fields tick() reads.
            return self._json(dict(REC.state(), ok=True, players=players_snapshot()))
        if p == "/config":
            return self._json({"ok": True, "host": camera_host(),
                               "configured": bool(camera_host()),
                               "mode": _load_config().get("mode", "manual"),
                               "mac": _load_config().get("mac", ""),
                               "resolved": camera_base_url()})
        if p == "/discover":
            mac = _load_config().get("mac") or ""
            ip, err = discover_camera(force=True)
            return self._json({"ok": ip is not None, "ip": ip, "mac": mac, "err": err,
                               "hint": "the camera only appears in ARP once something has "
                                       "talked to it since it came up"})
        if p == "/recordings":
            items = []
        if p == "/recordings":
            items = []
            if os.path.isdir(OUT):
                for f in sorted(os.listdir(OUT), reverse=True):
                    full = os.path.join(OUT, f)
                    size = 0
                    if os.path.isdir(full):
                        size = sum(os.path.getsize(os.path.join(full, x))
                                   for x in os.listdir(full) if x.endswith(".jpg"))
                    else:
                        size = os.path.getsize(full)
                    items.append({"name": f, "bytes": size, "dir": os.path.isdir(full)})
            return self._json({"ok": True, "out": OUT, "items": items[:40]})
        if p.startswith("/r/"):
            name = p[3:]
            full = os.path.join(OUT, name)
            ctype = ("video/x-motion-jpeg" if name.endswith(".mjpg") else
                     "video/mp4" if name.endswith(".mp4") else
                     "image/jpeg" if name.endswith(".jpg") else "application/octet-stream")
            return self._file(full, ctype)
        return self._json({"ok": False, "why": "not found"}, 404)


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with Server((BIND, PORT), Handler) as httpd:
        print("camview on http://%s:%d/  camera=http://%s  out=%s"
          % (BIND, PORT, camera_host() or "<UNSET - set it on the page>", OUT))
        httpd.serve_forever()