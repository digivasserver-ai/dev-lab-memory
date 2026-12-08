#!/root/bin/python3
"""calibrate - drive pulse.beat() through two worlds and print the confidence curve.

Run after editing pulse.py to re-measure the gate rather than trust it:
    /root/bin/python3 /root/lab_time/calibrate.py
"""
import json, os, signal, subprocess, sys
signal.signal(36, signal.SIG_IGN)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pulse

state = {}


def show(tag):
    print(f"{tag:<10} {state['confidence_state']:<10} "
          f"conf={state['confidence']:.3f}  "
          f"gate={'OPEN  ' if state['gate_open'] else 'CLOSED'}  "
          f"{state['last_decision']:<7} "
          f"verdict={str(state.get('last_verdict')):<12} "
          f"held={state.get('hold_streak')}")


print("-- PHASE A: a quiet world (9 beats) --")
for i in range(1, 10):
    state = pulse.beat(state)
    show(f"beat {i}")

print("-- PHASE B: a world that will not sit still (14 beats, odd ones carry traffic) --")
for i in range(1, 15):
    if i % 2 == 1:
        subprocess.run(["/root/inhouse-send", f"PULSE CALIBRATION traffic {i}",
                        "selftest", "ops", ""],
                       env=dict(os.environ, SENDER_SESSION="selftest"),
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    state = pulse.beat(state)
    show(f"beat {i}")

print("-- settlements: only edges, never a repeating level --")
for line in open(os.path.join(pulse.HOME, "journal.jsonl")):
    j = json.loads(line)
    if j.get("kind") == "settle":
        print(f"  {j['decision']:<7} {'FORCED' if j['forced'] else 'earned':<7} "
              f"conf={j['confidence']:.3f}  held={j.get('held')}  {j['reason']}")
