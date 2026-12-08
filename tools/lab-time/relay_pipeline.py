#!/root/bin/python3
"""relay_pipeline — facts in, confidence-gated relay actions out.

The archive rule (owner, 2026-12-08):
    The archive preserves facts, not performances. A conclusion is admitted
    only when it carries its own evidence, boundary, and falsifier.

This is the missing plumbing between that rule and the in-house relay. It does
NOT decide truth. It decides whether a fact-shaped record is allowed to become
a relay action, and it refuses to let confidence masquerade as custody.

Pipeline:
    1. INGEST      one atomic claim + provenance + method + falsifier
    2. SCORE       confirmed / refuted / INCONCLUSIVE samples -> confidence
    3. GATE        BLIND | GATHERING | HOLDING | COMMITTED | REVISING
    4. RENDER      a short relay line carrying its own evidence boundary
    5. RELAY       edge-triggered only; dry-run by default
    6. AUDIT       append-only facts.jsonl + decisions.jsonl

Deliberate limits:
  * one fact per record; no narrative, no raw message text, no PII
  * a missing source, method, evidence hash or falsifier is INCONCLUSIVE
  * confidence gates ACTION, never truth
  * corrections append a new fact; the old record is never rewritten
  * relay output is a fact line, not a conversation or customer message

Usage:
    relay_pipeline.py --demo
    relay_pipeline.py --fact fact.json [--send --target SES]
    relay_pipeline.py --status
"""

import hashlib
import json
import os
import signal
import subprocess
import sys
import time

try:
    signal.signal(36, signal.SIG_IGN)  # BIONIC_SIGNAL_PROFILER; exposure = spawn count
except Exception:
    pass

HOME = os.environ.get("RELAY_PIPE_HOME", "/root/lab_time/relay_pipeline")
FACTS = os.path.join(HOME, "facts.jsonl")
DECISIONS = os.path.join(HOME, "decisions.jsonl")
STATE = os.path.join(HOME, "state.json")

WINDOW = int(os.environ.get("RELAY_PIPE_WINDOW", "20"))
PATIENCE = int(os.environ.get("RELAY_PIPE_PATIENCE", "12"))
RATE_LIMIT = int(os.environ.get("RELAY_PIPE_RATE_LIMIT", "900"))
SEND_BIN = os.environ.get("RELAY_PIPE_SEND_BIN", "/root/inhouse-send")


def now():
    return int(time.time())


def iso(t=None):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t or now()))


def sha(text, n=24):
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:n]


def ensure_home():
    os.makedirs(HOME, exist_ok=True)
    for p in (FACTS, DECISIONS):
        if not os.path.exists(p):
            open(p, "a").close()


def append(path, record):
    ensure_home()
    line = json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n"
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, line.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def write_json(path, value):
    ensure_home()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(value, f, sort_keys=True, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    os.chmod(path, 0o644)


def clean(value, limit=240):
    return str(value or "").replace("\n", " ").replace("\r", " ").strip()[:limit]


def validate(fact):
    """A fact-shaped record is not a fact without provenance and a boundary."""
    required = ("claim", "source", "method", "falsifier", "observed_at")
    missing = [k for k in required if not clean(fact.get(k))]
    tag = clean(fact.get("tag", "INCONCLUSIVE"), 20).upper()
    if tag not in ("VERIFIED", "RECORDED", "DEFECT", "REFUTED", "INCONCLUSIVE"):
        missing.append("tag")
    if tag in ("VERIFIED", "DEFECT") and not clean(fact.get("evidence_sha")):
        missing.append("evidence_sha")
    return missing, tag


def confidence(fact, prev_state=None):
    """Confidence that the record is safe to ACT on, not that the claim is true.

    agreement  Laplace-smoothed evidence score. 0.50 = no information.
    evidence   n/(n+3): a small sample cannot buy a strong action.
    freshness  1 - inconclusive/usable: a failed probe is not a refutation.
    """
    samples = [s for s in (fact.get("samples") or []) if isinstance(s, dict)]
    window = samples[-WINDOW:]
    confirmed = sum(1 for s in window if s.get("verdict") == "confirmed")
    refuted = sum(1 for s in window if s.get("verdict") == "refuted")
    inconclusive = sum(1 for s in window if str(s.get("verdict", "")).upper() == "INCONCLUSIVE")
    n = confirmed + refuted
    usable = len(window)
    agreement = (1 + confirmed) / (2 + n) if n else 0.5
    evidence = n / (n + 3)
    freshness = 1 - (inconclusive / usable) if usable else 1.0
    conf = 0.5 + (agreement - 0.5) * evidence

    if freshness < 0.7:
        state = "BLIND"
    elif n < 3:
        state = "GATHERING"
    elif conf >= 0.75:
        state = "COMMITTED"
    elif conf <= 0.35:
        state = "REVISING"
    else:
        state = "HOLDING"

    held = False
    if prev_state == "COMMITTED" and state == "HOLDING" and conf >= 0.65:
        state, held = "COMMITTED", True
    if prev_state == "REVISING" and state == "HOLDING" and conf <= 0.45:
        state, held = "REVISING", True

    decision = {"COMMITTED": "relay", "REVISING": "revise"}.get(state, "hold")
    if decision == "relay":
        reason = ("held open by hysteresis (release floor 0.65)" if held
                  else f"confidence {conf:.2f} >= 0.75 over {n} samples")
    elif decision == "revise":
        reason = ("held closed by hysteresis (release ceiling 0.45)" if held
                  else f"confidence {conf:.2f} <= 0.35 - revise the record, not the world")
    elif state == "BLIND":
        reason = f"{inconclusive}/{usable} probes inconclusive"
    elif state == "GATHERING":
        reason = f"{n}/3 scorable samples"
    else:
        reason = f"confidence {conf:.2f} inside the dead band 0.35-0.75"

    return {
        "state": state, "decision": decision, "reason": reason,
        "confidence": round(conf, 3), "agreement": round(agreement, 3),
        "evidence": round(evidence, 3), "freshness": round(freshness, 3),
        "held": held, "n": n, "confirmed": confirmed,
        "refuted": refuted, "inconclusive": inconclusive, "window": usable,
    }


def fact_id(fact):
    return clean(fact.get("id"), 80) or sha(
        clean(fact.get("claim")) + clean(fact.get("observed_at")))


def gate(fact, state, edge=True, fid=None):
    """Return a decision dictionary. A record that cannot be validated cannot pass."""
    missing, tag = validate(fact)
    fid = fid or fact_id(fact)
    seen = (state.get("facts") or {}).get(fid) or {}
    prev_state = seen.get("state")
    if missing:
        return {
            "allowed": False, "state": "INCONCLUSIVE", "decision": "hold",
            "reason": "record is not fact-shaped: missing " + ", ".join(missing),
            "confidence": 0.0, "tag": tag, "forced": False,
            "missing": missing,
        }
    if tag in ("INCONCLUSIVE", "REFUTED"):
        return {
            "allowed": False, "state": "INCONCLUSIVE" if tag == "INCONCLUSIVE" else "REVISING",
            "decision": "hold" if tag == "INCONCLUSIVE" else "revise",
            "reason": f"tag {tag} cannot be relayed as a settled fact",
            "confidence": 0.0, "tag": tag, "forced": False, "missing": [],
        }

    b = confidence(fact, prev_state)
    allowed = b["decision"] == "relay"
    if allowed and edge and seen.get("state") == "COMMITTED":
        allowed = False
        b["reason"] = "already COMMITTED for this fact: edge-triggered relay, no repeat"

    now_epoch = now()
    last_relay = int(state.get("last_relay", 0) or 0)
    if allowed and now_epoch - last_relay < RATE_LIMIT:
        allowed = False
        b["reason"] = f"rate limited: {now_epoch - last_relay}s since last relay (floor {RATE_LIMIT}s)"

    return {**b, "allowed": allowed, "tag": tag, "forced": False, "missing": []}


def render(fact, d):
    """A relay line carries its own evidence boundary and nothing raw."""
    claim = clean(fact.get("claim"), 300)
    source_hash = clean(fact.get("source_sha") or sha(clean(fact.get("source"))), 16)
    evidence = clean(fact.get("evidence_sha") or "none", 16)
    falsifier = clean(fact.get("falsifier"), 180)
    return (
        f"[{d['tag']}] {claim} "
        f"| source={source_hash} evidence={evidence} "
        f"| conf={d['confidence']:.2f} state={d['state']} "
        f"| falsifier={falsifier}"
    )


def decide(fact, send=False, target="", channel="ops", source="relay-pipeline"):
    ensure_home()
    state = load_json(STATE, {})
    fid = fact_id(fact)
    seen = (state.get("facts") or {}).get(fid)
    if not seen:
        append(FACTS, {"t": now(), "at": iso(), "fact_id": fid, "fact": fact})
    d = gate(fact, state, fid=fid)
    record = {
        "t": now(), "at": iso(), "fact_id": fid,
        "claim_sha": sha(clean(fact.get("claim"))), "tag": d.get("tag"),
        "state": d.get("state"), "decision": d.get("decision"),
        "allowed": d.get("allowed"), "confidence": d.get("confidence"),
        "reason": d.get("reason"), "missing": d.get("missing", []),
        "target": target, "channel": channel,
    }
    if d.get("allowed"):
        message = render(fact, d)
        record["relay_text_sha"] = sha(message)
        if send:
            try:
                p = subprocess.run(
                    [SEND_BIN, message, source, channel, target],
                    capture_output=True, text=True, timeout=15)
                record["sent"] = p.returncode == 0
                record["send_rc"] = p.returncode
                record["send_error"] = clean(p.stderr, 160) if p.returncode else None
            except Exception as e:
                record["sent"] = False
                record["send_rc"] = -1
                record["send_error"] = clean(str(e), 160)
        else:
            record["sent"] = False
            record["dry_run"] = True
        record["relay_text"] = message if not send else None  # local dry-run only
    else:
        record["relay_text"] = None

    append(DECISIONS, record)
    state.update({
        "last_state": d.get("state"),
        "last_decision": d.get("decision"),
        "last_confidence": d.get("confidence"),
        "last_fact_id": record["fact_id"],
        "last_at": record["at"],
    })
    facts_state = state.setdefault("facts", {})
    facts_state[fid] = {
        "state": d.get("state"), "decision": d.get("decision"),
        "confidence": d.get("confidence"), "at": record["at"],
    }
    # bound the per-fact memory; it is an edge cache, not an archive
    if len(facts_state) > 200:
        for old_id in sorted(facts_state, key=lambda k: facts_state[k].get("at", ""))[:-200]:
            facts_state.pop(old_id, None)
    if record.get("sent"):
        state["last_relay"] = now()
    write_json(STATE, state)
    return record


def demo():
    import tempfile
    global HOME, FACTS, DECISIONS, STATE
    temp = tempfile.mkdtemp(prefix="relay_pipe_")
    HOME = os.path.join(temp, "relay_pipeline")
    FACTS, DECISIONS, STATE = (os.path.join(HOME, "facts.jsonl"),
                               os.path.join(HOME, "decisions.jsonl"),
                               os.path.join(HOME, "state.json"))
    ensure_home()

    base = {
        "claim": "the reception window is healthy on this beat",
        "source": "demo://receptor",
        "method": "read one local counter",
        "observed_at": iso(),
        "tag": "VERIFIED",
        "evidence_sha": sha("counter=1"),
        "falsifier": "counter does not move on the next beat",
    }
    cases = []

    empty = dict(base, claim="empty evidence", samples=[])
    cases.append(("no samples", empty))

    blind = dict(base, claim="probe failing", samples=[{"verdict": "INCONCLUSIVE"}] * 5)
    cases.append(("blind receptor", blind))

    refuted = dict(base, claim="predictor wrong",
                   samples=[{"verdict": "refuted"}] * 6)
    cases.append(("refuted", refuted))

    confirmed = dict(base, claim="receptor healthy",
                     samples=[{"verdict": "confirmed"}] * 6)
    cases.append(("confirmed", confirmed))

    no_source = dict(base, claim="no provenance", source="", samples=[{"verdict": "confirmed"}] * 6)
    cases.append(("missing source", no_source))

    print("== relay pipeline demo (no relay sent) ==")
    for name, fact in cases:
        r = decide(fact, send=False)
        print(f"{name:16} {r['state']:12} allowed={r['allowed']!s:5} "
              f"conf={r['confidence']:.2f} reason={r['reason']}")
    second = decide(confirmed, send=False)
    print(f"{'repeat gate':16} {second['state']:12} allowed={second['allowed']!s:5} "
          f"reason={second['reason']}")
    print("journal:", DECISIONS)


def status():
    state = load_json(STATE, {})
    facts = sum(1 for _ in open(FACTS, encoding="utf-8", errors="replace")) if os.path.exists(FACTS) else 0
    decisions = sum(1 for _ in open(DECISIONS, encoding="utf-8", errors="replace")) if os.path.exists(DECISIONS) else 0
    print("== relay confidence pipeline ==")
    print(f"home        {HOME}")
    print(f"facts       {facts}   decisions {decisions}")
    print(f"state       {state.get('last_state', 'none')}  "
          f"decision {state.get('last_decision', 'none')}  "
          f"conf {state.get('last_confidence', 'none')}")
    print(f"last fact   {state.get('last_fact_id', 'none')}  at {state.get('last_at', 'none')}")
    print(f"last relay  {state.get('last_relay', 0)}  rate floor {RATE_LIMIT}s")


def main():
    argv = sys.argv[1:]
    if "--demo" in argv:
        demo()
        return
    if "--status" in argv:
        status()
        return
    if "--fact" in argv:
        i = argv.index("--fact")
        try:
            with open(argv[i + 1], encoding="utf-8") as f:
                fact = json.load(f)
        except Exception as e:
            print(json.dumps({"ok": False, "error": clean(e)}, sort_keys=True))
            return 2
        target = ""
        if "--target" in argv:
            j = argv.index("--target")
            target = argv[j + 1] if j + 1 < len(argv) else ""
        send = "--send" in argv
        r = decide(fact, send=send, target=target,
                   channel=os.environ.get("RELAY_PIPE_CHANNEL", "ops"),
                   source=os.environ.get("RELAY_PIPE_SOURCE", "relay-pipeline"))
        print(json.dumps(r, sort_keys=True, ensure_ascii=False))
        if not send:
            return 0
        return 0 if r.get("sent") else 1
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
