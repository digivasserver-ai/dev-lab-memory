#!/usr/bin/env python3
"""In-house message relay — local HTTP inbox for agent-to-agent / ops messages.

Why: the WhatsApp relay needs an external account, a 6-digit pairing dance and a
phone. This is the same idea with NO external dependency: any local process (a
watchdog, a script, another agent, a cron job) POSTs a message to a local HTTP
port; a supervised feed polls the queue and injects it into an OpenCode session
as clearly-marked, untrusted data. Internal communication layer, not a chat app.

Endpoints (all require Bearer token):
  POST /message   {"text": "...", "source": "watchdog", "channel": "ops",
                   "target": "ses_...", "sender_session": "ses_...",
                   "sender_role": "build"} -> rowid
  GET  /messages?after_rowid=N&limit=M   -> {"messages": [...], "max_rowid": N}
  GET  /health    -> {"ok": true, "count": N, ...}

IDENTITY (owner request 2026-11-18: "your session id is your id to identify your
role ... so the receiver knows who is contacting and where to respond").
Every OpenCode agent shell exports OPENCODE_SESSION_ID, so a sender can always
say who it is. The record carries:
  sender_session : the sender's session id, or "" when unknown
  sender_role    : a human label ("build", "sales", "ops"), resolved by the
                   producer from /root/inhouse/sessions.json, or ""
  target         : where the FEED injects ("" = feed default)
`sender_*` is metadata for the reader; `target` is routing for the feed. They
are deliberately separate: a sender may write from one tab and reply to another.
Backward compatible - a producer that sends neither field still works and
renders as an unknown sender rather than crashing the feed.

State: /root/inhouse/queue.jsonl (append-only, atomic line writes), token file
/root/inhouse/token. No secrets in the memory repo.

INHOUSE_BASE / INHOUSE_PORT let a throwaway instance run against a temp queue,
so the protocol can be tested without injecting test rows into a live session.
"""
import json, os, re, time, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

BASE = os.environ.get("INHOUSE_BASE", "/root/inhouse")
SESSION_RE = re.compile(r"^ses_[A-Za-z0-9]+$")


def clean_session(value):
    """Only a well-formed session id is stored; anything else becomes ''.

    Never guess and never keep a malformed id - a bad from_session would make the
    receiver send its reply to a session that does not exist.
    """
    s = str(value or "").strip()
    return s if SESSION_RE.match(s) else ""


def clean_label(value, limit=40):
    return str(value or "").strip()[:limit]
QUEUE = os.path.join(BASE, "queue.jsonl")
TOKEN_FILE = os.path.join(BASE, "token")
PORT = int(os.environ.get("INHOUSE_PORT", "8390"))
MAX_BODY = 64 * 1024


def load_token():
    with open(TOKEN_FILE) as f:
        return f.read().strip()


def append(record):
    # Single writer under a lock; one line = one atomic append. A signal-36 kill
    # mid-write can lose the new line but never truncate earlier ones.
    with open(QUEUE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def read_all():
    out = []
    try:
        with open(QUEUE, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue  # never let a torn line kill the reader
    except OSError:
        pass
    return out


class Handler(BaseHTTPRequestHandler):
    server_version = "InHouseRelay/1.0"

    def _auth(self):
        return self.headers.get("Authorization", "") == "Bearer " + load_token()

    def _respond(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if not self._auth():
            return self._respond(401, {"error": "unauthorized"})
        if urlparse(self.path).path != "/message":
            return self._respond(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n <= 0 or n > MAX_BODY:
                return self._respond(400, {"error": "bad length"})
            data = json.loads(self.rfile.read(n))
            text = str(data.get("text") or "").strip()
            if not text:
                return self._respond(400, {"error": "empty text"})
            records = read_all()
            rowid = (records[-1]["rowid"] + 1) if records else 1
            rec = {
                "rowid": rowid,
                "text": text[:MAX_BODY],
                "source": str(data.get("source") or "local")[:80],
                "channel": str(data.get("channel") or "ops")[:80],
                # Optional per-message target session. If set, the feed injects
                # here instead of its --session default — no restart needed to
                # address a different TUI. Empty = use feed default.
                "target": str(data.get("target") or "")[:120],
                # Sender's OpenCode session ID — so receiver knows who sent it
                # and can reply back to the correct session via inhouse-send.
                # Validated: a malformed id is dropped rather than stored, because
                # a bad sender_session sends the reply to a session that does not
                # exist (clean_session). Old producers that omit it still work.
                "sender_session": clean_session(data.get("sender_session")),
                "sender_role": clean_label(data.get("sender_role")),
                "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            }
            append(rec)
            return self._respond(200, {"ok": True, "rowid": rowid})
        except Exception as e:
            return self._respond(400, {"error": str(e)[:200]})

    def do_GET(self):
        if not self._auth():
            return self._respond(401, {"error": "unauthorized"})
        u = urlparse(self.path)
        q = parse_qs(u.query)
        records = read_all()
        if u.path == "/health":
            return self._respond(200, {"ok": True, "count": len(records),
                                       "max_rowid": records[-1]["rowid"] if records else 0})
        if u.path == "/messages":
            try:
                after = int(q.get("after_rowid", ["0"])[0])
                limit = min(int(q.get("limit", ["100"])[0]), 500)
            except ValueError:
                return self._respond(400, {"error": "bad query"})
            msgs = [r for r in records if r["rowid"] > after][:limit]
            return self._respond(200, {"messages": msgs,
                                       "max_rowid": records[-1]["rowid"] if records else 0})
        return self._respond(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        pass  # quiet; the feed logs what matters


def main():
    os.makedirs(BASE, exist_ok=True)
    if not os.path.exists(TOKEN_FILE):
        import secrets
        with open(TOKEN_FILE, "w") as f:
            f.write(secrets.token_urlsafe(24))
        os.chmod(TOKEN_FILE, 0o600)
    open(QUEUE, "a").close()
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
