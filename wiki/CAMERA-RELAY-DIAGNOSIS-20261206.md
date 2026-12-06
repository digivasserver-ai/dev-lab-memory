# Correction: the relay was never mis-aimed, and the camera is genuinely gone (2026-12-06, late)

A correction to `41w`, made the same evening, because a probe I trusted gave the wrong answer.

## What I got wrong

I read `/proc/27881/environ`, saw no `CAM_HOST`, and concluded the relay had been running for
nine hours aimed at nothing - that its `[Errno 113] No route to host` was an artefact of an
empty host rather than a real failure. **Wrong**, and a direct test refutes it:

```
urllib on "http:///image.jpg"        (empty host)  -> URLError: **no host given**
urllib on "http://192.168.1.73/image.jpg"          -> URLError: **[Errno 113] No route to host**
```

Two different errors for two different causes. The running relay reports the *second* one, so
it was always aimed at a real host. The environment variable was absent and irrelevant: the
default lives in the **code** (`CAM_HOST = os.environ.get("CAM_HOST", "192.168.1.73")`), and a
running Python process keeps the code it parsed at start.

The process has been up **9 h 04 m** and loaded `server.py` before the edit that removed the
hardcoded default, so the default is still live in memory. The patch on disk (fail loudly when
`CAM_HOST` is unset, `ast.parse` clean, and verified to refuse to start without it) is **not
live**, because editing a file does not edit a running process - the same rule that cost me the
`gh api` 401 after the token rotation.

## The camera, independently of any of this

```
192.168.1.73:80  -> errno 113  EHOSTUNREACH
192.168.1.73:443 -> errno 113  EHOSTUNREACH
D-Link MAC b0:c5:54 in /proc/net/arp : 0
complete ARP entries on wlan0        : 1   (was 9 four hours ago)
```

Four hours after the owner's first report, the camera's ARP entry has **expired entirely** -
not merely failed, gone - and nothing with that MAC is on the network at all. Only the ONT
(`.254`) still resolves, so the phone's Wi-Fi and AP are fine; the camera is absent, not
unresponsive. Consistent with the owner's *"i think it was a power issue but its still down"*:
a power-cycle that does not bring it back points at the power supply or the unit, not a
transient brown-out.

## The durable rule this cost me

**Never infer a process's configuration from its environment when the configuration has a
default in code.** Two sources of truth, and I read the one that did not apply. The way to
settle it is to test the observable consequence - here, what error an empty host actually
produces - and the two errors turned out to be different, which is exactly what made the
distinction decidable.

Second rule: **a patch on disk is not a patch in a process.** Both of this session's "still
broken" readings came from the same place - the rotated token and the edited server - and both
were fixed only by restarting or re-sourcing, not by fixing the file.

## Evidence tags

- **VERIFIED** (2026-12-06, live): the two distinct `urllib` errors for empty vs real host; the
  relay's `/status` reporting `[Errno 113] No route to host`; relay pid 27881 uptime 9 h 04 m;
  the patched `server.py` refusing to start without `CAM_HOST` and parsing clean; TCP 80 and
  443 `EHOSTUNREACH`; 0 D-Link MACs in ARP; 1 complete ARP entry.
- **CORRECTED** (this entry): `41w`'s statement that the relay was aimed at an empty host.
- **REFUTED**: "the relay is mis-configured" as the cause of the camera outage.
- **INCONCLUSIVE**: whether the camera's power supply or the unit itself has failed - nothing
  on this network can see it, and a dead device presents exactly like an absent one.
