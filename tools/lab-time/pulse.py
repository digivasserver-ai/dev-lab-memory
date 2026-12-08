#!/root/bin/python3
"""pulse — the lab's first receptor, one beat, one fraction of consciousness.

The idea (owner, 2026-12-08):
    time is a fraction of consciousness. A system is awake for exactly the
    interval it can account for, and blind for the rest. So the unit of the lab
    is not a job, it is an INTERVAL: [t0, t1, receptor, attended|blind].

This loop does four things and nothing else:
    1. RECEPTOR  read one sensor (the in-house relay queue) and record the interval
    2. PREDICT   state what the next beat should see, with its falsifier
    3. CHECK     score the previous prediction: confirmed | refuted | INCONCLUSIVE
    4. FRACTION  aware_seconds / elapsed_seconds, and the present width (beat)

Deliberate limits:
  * the queue's message TEXT is never stored - only rowid, source, channel,
    sender_role and a sha256 fingerprint (the lab's fingerprint-only audit rule)
  * no spawn per beat; the only child is one relay pulse, and only on change
  * one process. Exposure = spawn count, not duration (signal 36).
  * an unreadable queue is BLIND and INCONCLUSIVE, never zero new messages

Usage:  pulse.py --beat     one pass (cron-safe, testable)
        pulse.py --watch    the loop
        pulse.py --status   the consciousness meter
"""
import hashlib, json, os, signal, subprocess, sys, time, urllib.request

signal.signal(36, signal.SIG_IGN)

HOME  = os.path.dirname(os.path.abspath(__file__))
QUEUE = "/root/inhouse/queue.jsonl"
STATE = os.path.join(HOME, "state.json")
TLINE = os.path.join(HOME, "timeline.jsonl")
JOUR  = os.path.join(HOME, "journal.jsonl")
HEART = os.path.join(HOME, "heartbeat")
TICK  = int(os.environ.get("PULSE_BEAT", "60"))     # the present width, seconds
PULSE_ON = os.environ.get("PULSE_RELAY", "1") != "0"
PATIENCE = int(os.environ.get("PULSE_PATIENCE", "12"))   # beats held before a forced call
WINDOW   = int(os.environ.get("PULSE_WINDOW", "20"))     # checks a belief is read over

# ---- the rotor (small model, optional) ---------------------------------------
# The 0-MB core above decides WHEN. The rotor decides WHAT, and only when the
# gate opens. Default off: set PULSE_ROTOR=lab-rotor (or any ollama model name).
# A 508 MB / 0.8B Q4 model is the measured floor here; "small function", not a
# resident chat. Failure is INCONCLUSIVE, never a guess.
ROTOR      = (os.environ.get("PULSE_ROTOR", "") or os.environ.get("PULSE_MODEL", "")).strip()
OLLAMA     = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
ROTOR_TIMEOUT = int(os.environ.get("PULSE_ROTOR_TIMEOUT", "45"))


def ask_small(prompt):
    """One grounded question -> one short answer. (answer, err)"""
    if not ROTOR:
        return None, "rotor disabled"
    body = json.dumps({
        "model": ROTOR,
        "stream": False,
        "think": False,
        "options": {"temperature": 0.1, "num_predict": 64},
        "messages": [
            {"role": "system",
             "content": ("You are the lab rotor, a small decision function inside a phone lab. "
                         "Reply with one short line only. When asked to classify, reply with "
                         "exactly one of the allowed labels. Never guess; if evidence is missing "
                         "reply INCONCLUSIVE.")},
            {"role": "user", "content": prompt},
        ],
    }).encode()
    req = urllib.request.Request(
        OLLAMA + "/api/chat", data=body,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=ROTOR_TIMEOUT) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        msg = (data.get("message") or {})
        ans = (msg.get("content") or "").strip()
        # some models leak a thinking preamble; keep the last non-empty line
        lines = [ln.strip() for ln in ans.splitlines() if ln.strip()]
        ans = lines[-1] if lines else ""
        if not ans:
            return None, "empty answer"
        return ans[:240], None
    except Exception as e:
        return None, str(e)[:160]



def now():
    return int(time.time())


def write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def load_json(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return default


def append(path, obj):
    with open(path, "a") as f:
        f.write(json.dumps(obj, sort_keys=True) + "\n")


# Identity of our own heartbeat, as it is written into the relay row.
#
# DEFECT 1, found by running this: the first filter used source == "pulse", but
# "pulse" is also the CHANNEL name - so rows 1711/1712, two real acks from the
# build tab, carried the same source and were silently thrown away. The
# discriminator must be the sender's SESSION, never the source string.
SELF = os.environ.get("PULSE_SELF", "lab-pulse")


def sense_relay():
    """Read the queue. Fingerprint only - never the text.

    Two cursors on purpose:
      max_rowid  - the true end of the file (housekeeping, keep advancing)
      max_signal - the end of the file EXCLUDING our own pulses
    A loop whose heartbeat lands in its own sensor will confirm itself forever.
    Found by running this: beat 3 saw growth that was its own relay pulse.
    """
    try:
        rows = 0
        max_rowid = 0
        max_signal = 0
        last_ts = None
        with open(QUEUE) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rows += 1
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                rid = int(r.get("rowid") or 0)
                if rid > max_rowid:
                    max_rowid = rid
                    last_ts = r.get("ts")
                if r.get("sender_session") != SELF and rid > max_signal:
                    max_signal = rid
        return {"ok": True, "rows": rows, "max_rowid": max_rowid,
                "max_signal": max_signal, "last_ts": last_ts}
    except Exception as e:
        return {"ok": False, "reason": f"{type(e).__name__}: {e}"}


def fingerprint(prev_max, cur_max):
    """Which senders drove the delta - names only, no content, own pulses excluded."""
    out = []
    if cur_max <= prev_max:
        return out
    try:
        with open(QUEUE) as f:
            for line in f:
                try:
                    r = json.loads(line)
                except Exception:
                    continue
                if r.get("sender_session") == SELF:
                    continue
                if int(r.get("rowid") or 0) > prev_max:
                    out.append({
                        "rowid": r.get("rowid"),
                        "source": r.get("source", ""),
                        "channel": r.get("channel", ""),
                        "role": r.get("sender_role", ""),
                        "fp": hashlib.sha256(
                            str(r.get("text", "")).encode()).hexdigest()[:12],
                    })
    except Exception:
        pass
    return out


def pulse(text):
    """The heartbeat's DESTINATION: the in-house relay, on change only."""
    if not PULSE_ON:
        return False
    try:
        subprocess.run(["/root/inhouse-send", text, "pulse", "ops", ""],
                       timeout=8, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL,
                       env=dict(os.environ, SENDER_SESSION=SELF))
        return True
    except Exception:
        return False


def belief(prev_state=None, window=WINDOW):
    """Confidence: how much the record supports the predictor, and what to do.

    Three quantities kept separate, because they fail differently:
      agreement  Laplace-smoothed hit rate. 0.50 = NO INFORMATION, not "half right".
      evidence   n/(n+3). How much a decision this many samples can carry.
      freshness  1 - blind ratio. A failed probe is the ABSENCE of evidence and
                 must never read as a confirmation or a refutation.

    The answer is a gate with hysteresis, not a number:
      COMMITTED  -> advance  act on the prediction
      REVISING   -> revise   the predictor is wrong; change the model, not the world
      HOLDING    -> hold     dead band 0.35-0.75: keep sampling, change nothing
      GATHERING  -> hold     fewer than 3 scorable samples
      BLIND      -> hold     the receptor is failing; fix it before deciding
    """
    checks = []
    try:
        with open(JOUR) as f:
            for line in f:
                try:
                    j = json.loads(line)
                except Exception:
                    continue
                if j.get("kind") == "check":
                    checks.append(j.get("verdict"))
    except Exception:
        pass

    w = checks[-window:]
    c = w.count("confirmed")
    r = w.count("refuted")
    i = w.count("INCONCLUSIVE")
    n = c + r
    usable = len(w)
    agreement = (1 + c) / (2 + n) if n else 0.5
    evidence  = n / (n + 3)                       # 0.50 at n=3, 0.80 at n=12
    freshness = 1 - (i / usable) if usable else 1.0   # no samples yet is not blindness
    conf = 0.5 + (agreement - 0.5) * evidence

    if freshness < 0.7:
        st = "BLIND"
    elif n < 3:
        st = "GATHERING"
    elif conf >= 0.75:
        st = "COMMITTED"
    elif conf <= 0.35:
        st = "REVISING"
    else:
        st = "HOLDING"

    # hysteresis: a decided state is not abandoned on one marginal sample
    held = False
    if prev_state == "COMMITTED" and st == "HOLDING" and conf >= 0.65:
        st = "COMMITTED"
        held = True
    if prev_state == "REVISING" and st == "HOLDING" and conf <= 0.45:
        st = "REVISING"
        held = True

    decision = {"COMMITTED": "advance", "REVISING": "revise"}.get(st, "hold")
    if decision == "advance":
        reason = (f"held at COMMITTED by hysteresis (conf {conf:.2f}, release floor 0.65)"
                  if held else f"confidence {conf:.2f} >= 0.75 over {n} samples")
    elif decision == "revise":
        reason = (f"held at REVISING by hysteresis (conf {conf:.2f}, release ceiling 0.45)"
                  if held else f"confidence {conf:.2f} <= 0.35 - the predictor, not the world")
    elif st == "BLIND":
        reason = f"the receptor is failing: {i}/{usable} probes inconclusive"
    elif st == "GATHERING":
        reason = f"{n}/3 scorable samples"
    else:
        reason = f"confidence {conf:.2f} inside the dead band 0.35-0.75"

    return {"state": st, "decision": decision, "reason": reason,
            "confidence": round(conf, 3), "agreement": round(agreement, 3),
            "evidence": round(evidence, 3), "freshness": round(freshness, 3),
            "held": held,
            "n": n, "confirmed": c, "refuted": r, "inconclusive": i,
            "window": usable}


def corpus_hit():
    """One bounded LEBA hit for grounding: SHA + title only, never message text.

    A model must not be fed a customer message or a raw queue row. This returns
    one existing corpus row's fingerprint and title, so the call can be audited
    without storing content. Missing DB is INCONCLUSIVE, not an error to guess.
    """
    db = os.environ.get("PULSE_CORPUS_DB", "/root/leba-corpus/leba.db")
    try:
        import sqlite3
        con = sqlite3.connect(db)
        row = con.execute("SELECT sha, title FROM chunks WHERE sha IS NOT NULL "
                          "ORDER BY id DESC LIMIT 1").fetchone()
        con.close()
        if row:
            return {"sha": str(row[0])[:24], "title": str(row[1])[:120]}
    except Exception:
        pass
    return None


def beat(state):
    t0 = now()
    s = sense_relay()

    # ---- 1. interval recorded FIRST: awareness is about time, not outcome
    # DEFECT 8, found 2026-12-08 by asking what the record says about the gaps.
    # The state used to be taken from THIS sample and applied to the whole
    # preceding interval. So a 20-minute stop followed by a healthy beat stamped
    # 1242 s "attended" - the health of the RETURN vouched for the ABSENCE.
    # Measured: 1 of 4 wide intervals was a cross-run break, and it alone made
    # awareness read 1.000. Unobserved time is a third state, not attended and
    # not blind: we did not look, so we do not know, and the record must say so.
    prev = state.get("last_sample", t0)
    gap = max(0, t0 - prev)
    if gap > 2 * TICK:
        iv_state = "unobserved"          # the loop was not running; nobody looked
    else:
        iv_state = "attended" if s["ok"] else "blind"
    interval = {
        "t0": prev,
        "t1": t0,
        "receptor": "relay",
        "state": iv_state,
        "gap_s": gap,
    }
    append(TLINE, interval)

    # ---- 2. score the previous prediction against THIS sample
    q = state.get("question")
    verdict = None
    if q and s["ok"]:
        # DEFECT 2, found by running this: the question's baseline was
        # max_signal but the check read max_rowid, so our own heartbeat pulse
        # scored as world traffic and the loop confirmed itself. One cursor per
        # question - the same one that formed it.
        grew = s["max_signal"] > q["baseline"]
        want = q["expect_growth"]          # True = expect new traffic
        verdict = "confirmed" if grew == want else "refuted"
    elif q:
        verdict = "INCONCLUSIVE"

    if verdict:
        append(JOUR, {"t": t0, "kind": "check", "verdict": verdict,
                      "question": q, "observed_signal": s.get("max_signal"),
                      "observed_total": s.get("max_rowid")})

    # ---- 2b. the confidence gate: move on, or hold on
    b = belief(prev_state=state.get("confidence_state"))
    decision, reason, forced = b["decision"], b["reason"], False
    hold_streak = state.get("hold_streak", 0)
    if decision == "hold":
        hold_streak += 1
        # Patience: an undecided loop is still a decision, and holding forever is
        # the exact failure a confidence system exists to prevent. When the beat
        # budget runs out, decide on the majority and SAY it was forced.
        if hold_streak >= PATIENCE and b["n"] >= 3:
            decision = "advance" if b["agreement"] >= 0.5 else "revise"
            forced = True
            # reset, or a spent patience fires on every following beat - the same
            # level-vs-edge bug as the settle lines, one layer down
            hold_streak = 0
            reason = f"patience spent: {PATIENCE} beats held, deciding on majority"
            # the record must not say HOLDING while the gate is open - a forced
            # call is a third thing: acted on a deadline, not on confidence
            b["state"] = "PROVISIONAL"
    else:
        hold_streak = 0

    # Edge-triggered: a decision is an EVENT, not a level. Re-announcing the same
    # state every beat is the same defect as the heartbeat in the inbox - the loop
    # becoming the loudest thing in its own record. Found by reading the settle
    # lines: "advance" fired on six consecutive beats at 0.69, 0.65, 0.67.
    transition = b["state"] != state.get("confidence_state")
    if decision in ("advance", "revise") and q and (transition or forced):
        append(JOUR, {"t": t0, "kind": "settle", "question": q,
                      "state": b["state"], "confidence": b["confidence"],
                      "decision": decision, "forced": forced, "reason": reason,
                      "held": b["held"]})
        if decision == "revise":
            # Change the model, never the observation: invert the traffic heuristic.
            state["model"] = "all" if state.get("model", "any") == "any" else "any"

    gate_open = decision == "advance"

    # ---- 2c. the rotor: one bounded model call, ONLY on an earned/forced gate
    # The core above decides WHEN. This function decides WHAT, and is not a chat.
    # It never sees queue text: the prompt contains counts plus one corpus sha.
    # No call when blind/gathering/holding; no call on a repeated open gate.
    rotor_event = None
    rotor_call = ROTOR and gate_open and (transition or forced) and s["ok"]
    if rotor_call:
        hit = corpus_hit()
        prompt = (
            "Classify the lab receptor state from these facts. Reply with exactly "
            "one of: ACTIVE, QUIET, INCONCLUSIVE.\n"
            f"relay_ok={bool(s['ok'])} signal={s.get('max_signal')} "
            f"delta={delta} confidence={b['confidence']} "
            f"forced={forced}\n"
            f"corpus_sha={hit['sha'] if hit else 'none'}\n"
            "Use INCONCLUSIVE when the evidence is absent. One label only."
        )
        answer, err = ask_small(prompt)
        rotor_event = {"t": t0, "kind": "model", "model": ROTOR,
                       "gate": b["state"], "forced": bool(forced),
                       "answer": answer, "error": err,
                       "corpus_sha": hit["sha"] if hit else None,
                       "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()[:16]}
        append(JOUR, rotor_event)

    # ---- 3. form the next prediction from the last three beats (own pulses excluded)
    hist = state.get("growth_history", [])[-2:]
    seen_growth = None
    if s["ok"] and state.get("cursor_signal") is not None:
        seen_growth = s["max_signal"] > state["cursor_signal"]
    if s["ok"]:
        hist = hist + [bool(seen_growth)]
        model = state.get("model", "any")   # "any" = traffic repeats; "all" = it must sustain
        expect_growth = any(hist) if model == "any" else (len(hist) >= 2 and all(hist))
        question = {"baseline": s["max_signal"], "expect_growth": expect_growth,
                    "falsifier": f"max_signal {'stays at' if expect_growth else 'moves off'} "
                                 f"{s['max_signal']} before the next beat"}
    else:
        question = None

    # ---- 4. delta fingerprint + state change detection
    delta = fingerprint(state.get("cursor_signal") or 0, s.get("max_signal") or 0)
    changed = bool(delta)
    recovered = (not s["ok"]) is False and state.get("was_blind")

    if verdict:
        append(JOUR, {"t": t0, "kind": "observe", "delta": delta,
                      "verdict": verdict})

    # ---- heartbeat destination: anomaly only, and rate-limited
    # Traffic is already visible in the queue. A pulse that announces "3 new
    # messages" makes the heartbeat the loudest thing in the sensor - measured
    # on the first run: our own pulse was read back as world traffic, and the
    # build tab acked it, adding more rows. A pulse announces WRONG or RECOVERED.
    anomaly = (verdict == "refuted") or recovered
    last_pulse = state.get("last_pulse", 0)
    cooled = (t0 - last_pulse) >= 900          # never more than one per 15 min
    if anomaly and cooled:
        msg = (f"[lab pulse] anomaly on relay receptor: verdict {verdict}, "
               f"max_signal {s.get('max_signal')}, "
               f"beat {TICK}s. No action required.")
        if pulse(msg):
            append(JOUR, {"t": t0, "kind": "pulse", "relayed": True,
                          "reason": verdict or "recovered"})
            state["last_pulse"] = t0

    state.update({
        "last_sample": t0,
        "cursor": s.get("max_rowid"),
        "was_blind": not s["ok"],
        "question": question,
        "growth_history": hist,
        "sample": s,
        "last_verdict": verdict or state.get("last_verdict"),
        "confidence_state": b["state"],
        "confidence": b["confidence"],
        "agreement": b["agreement"],
        "gate_open": gate_open,
        "rotor_event": rotor_event,
        "last_decision": decision,
        "last_decision_reason": reason,
        "hold_streak": hold_streak,
        "fired": state.get("fired", 0) + 1,
    })
    write_json(STATE, state)
    write_json(HEART, {"epoch": now(), "pid": os.getpid()})
    return state


def fraction(state):
    """aware_seconds / elapsed_seconds, over the whole record.

    Three states, not two. An interval where the loop was not running is
    `unobserved`: it enters the denominator because it is elapsed time, and it
    does not enter the numerator because nobody was looking. Blind is different -
    there we looked and the probe failed.
    """
    aware = blind = unobserved = 0
    first = last = None
    covered = 0
    reclassified = 0
    try:
        with open(TLINE) as f:
            for line in f:
                try:
                    iv = json.loads(line)
                except Exception:
                    continue
                d = max(0, int(iv["t1"]) - int(iv["t0"]))
                covered += d
                if first is None:
                    first = int(iv["t0"])
                last = int(iv["t1"])
                state = iv.get("state")
                # Read-time correction (2026-12-08). Rows written before defect 8
                # was fixed still carry a two-state label. The row is NOT rewritten
                # - it is the historical record and keeps what it said. The derived
                # figure applies the corrected rule, so the meter stops vouching
                # for time nobody watched while the evidence stays intact.
                if d > 2 * TICK and state in ("attended", "blind"):
                    state = "unobserved"
                    reclassified += 1
                if state == "attended":
                    aware += d
                elif state == "unobserved":
                    unobserved += d
                else:
                    blind += d
    except Exception:
        pass
    total = (aware + blind + unobserved) or 1
    return {"aware_s": aware, "blind_s": blind, "unobserved_s": unobserved,
            "elapsed_s": total, "covered_s": covered,
            "reclassified_intervals": reclassified,
            "awareness": round(aware / total, 4),
            "present_width_s": TICK,
            "first": first, "last": last}


def status(state):
    fr = fraction(state)
    checks = []
    try:
        with open(JOUR) as f:
            for line in f:
                try:
                    j = json.loads(line)
                except Exception:
                    continue
                if j.get("kind") == "check":
                    checks.append(j["verdict"])
    except Exception:
        pass
    c = checks.count("confirmed")
    r = checks.count("refuted")
    i = checks.count("INCONCLUSIVE")
    acc = round(c / (c + r), 3) if (c + r) else None
    hb_age = None
    try:
        raw = open(HEART).read().strip()
        try:
            stamp = int(json.loads(raw)["epoch"])     # beat() writes JSON
        except Exception:
            stamp = int(raw.split()[0])               # tolerate "epoch pid"
        hb_age = now() - stamp
    except Exception:
        pass
    print("== lab pulse ==")
    print(f"receptor      relay queue ({QUEUE})")
    print(f"beat          {TICK}s  -> the present is {TICK}s wide")
    print(f"awareness     {fr['awareness']:.2%}  "
          f"({fr['aware_s']}s aware / {fr['blind_s']}s blind / "
          f"{fr['unobserved_s']}s unobserved of {fr['elapsed_s']}s)")
    if fr.get("reclassified_intervals"):
        print(f"              {fr['reclassified_intervals']} historical interval(s) "
              f"re-read as unobserved (rows left unchanged; correction appended)")
    print(f"predictions   confirmed={c} refuted={r} inconclusive={i} "
          f"accuracy={acc if acc is not None else 'undefined'}")
    b = belief(prev_state=state.get("confidence_state"))
    print(f"confidence    {b['confidence']:.2f}  [{b['state']}]  "
          f"agreement={b['agreement']:.2f} evidence={b['evidence']:.2f} "
          f"freshness={b['freshness']:.2f} over {b['window']} checks")
    print(f"decision      {b['decision'].upper()}  gate {'OPEN' if b['decision'] == 'advance' else 'CLOSED'}"
          f"  ({b['reason']})")
    print(f"held          {state.get('hold_streak', 0)}/{PATIENCE} beats"
          f"   model={state.get('model', 'any')}")
    print(f"cursor        rowid {state.get('cursor')}   beats={state.get('fired', 0)}")
    print(f"rotor         {ROTOR or 'disabled'}   (calls only on an earned/forced gate)")
    print(f"heartbeat     {'fresh ' + str(hb_age) + 's' if hb_age is not None else 'absent'}")
    print(f"open question {json.dumps(state.get('question'))}")


def ask_once(state, force=False):
    """One bounded rotor call. Gate must be open unless force=True.
    Forced calls are recorded as forced=true (PROVISIONAL), never as earned."""
    b = belief(prev_state=state.get("confidence_state"))
    gate_open = b["decision"] == "advance"
    if not ROTOR:
        return {"called": False, "reason": "rotor disabled (set PULSE_ROTOR=lab-rotor)"}
    if not gate_open and not force:
        return {"called": False, "reason": f"gate closed: {b['state']} conf={b['confidence']}",
                "gate": b["state"], "confidence": b["confidence"]}
    hit = corpus_hit()
    prompt = (
        "Classify the lab receptor state from these facts. Reply with exactly "
        "one of: ACTIVE, QUIET, INCONCLUSIVE.\n"
        f"relay_ok=unknown_from_status signal={state.get('cursor')} "
        f"confidence={b['confidence']} forced={force}\n"
        f"corpus_sha={hit['sha'] if hit else 'none'} corpus_title={(hit['title'][:60] if hit else 'none')}\n"
        "Use INCONCLUSIVE when the evidence is absent. One label only."
    )
    answer, err = ask_small(prompt)
    event = {"t": now(), "kind": "model", "model": ROTOR,
             "gate": b["state"], "forced": bool(force),
             "gate_open": gate_open,
             "answer": answer, "error": err,
             "corpus_sha": hit["sha"] if hit else None,
             "corpus_title": (hit["title"][:80] if hit else None),
             "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()[:16]}
    append(JOUR, event)
    state["last_rotor"] = event
    write_json(STATE, state)
    return {"called": True, **event}


def main():
    argv = sys.argv[1:]
    os.makedirs(HOME, exist_ok=True)
    state = load_json(STATE, {})
    if "--status" in argv:
        status(state)
        return
    if "--ask" in argv:
        print(json.dumps(ask_once(load_json(STATE, {}), force=False), ensure_ascii=False))
        return
    if "--ask-force" in argv:
        print(json.dumps(ask_once(load_json(STATE, {}), force=True), ensure_ascii=False))
        return
    if "--beat" in argv:
        st = beat(state)
        write_json(HEART, {"epoch": now(), "pid": os.getpid()})
        print(json.dumps({"verdict": st.get("last_verdict"),
                          "confidence": st.get("confidence"),
                          "state": st.get("confidence_state"),
                          "decision": st.get("last_decision"),
                          "gate": "open" if st.get("gate_open") else "closed",
                          "cursor": st.get("cursor"),
                          "question": st.get("question")}, sort_keys=True))
        return
    if "--watch" in argv:
        while True:
            st = beat(load_json(STATE, {}))
            write_json(HEART, {"epoch": now(), "pid": os.getpid()})
            time.sleep(TICK - (now() % TICK))
        return
    print(__doc__)


if __name__ == "__main__":
    main()
