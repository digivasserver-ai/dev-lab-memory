#!/usr/bin/env python3
"""kazang_endpoint_probe.py - map which Phoenix API paths exist, without side effects.

WHY: wiki/KAZANG-PHOENIX-RE.md lists the operator *functions* but several wire
paths were never recovered from the jadx annotations (only 4 @POST annotations
survive in that build). The dex string table proves the verb names exist; this
probe proves which of them are real HTTP paths.

SAFETY:
  * session_uuid is a dummy, so auth is rejected before any business logic.
  * NEVER probes authClient (a failed login can trip response_code 41
    AuthLockedOut on the real operator account).
  * NEVER probes requestPaymentURL/Confirm (step 2 sends a real SMS).
  * No credentials are read or sent.

Signal 36: trap '' 36 is set by the shell wrapper; this process must never be
spawned in a tight loop.
"""
import json
import ssl
import sys
import time
import urllib.error
import urllib.request

BASE = "https://api.kazang.net/apimanager/api_rest/v1/"
UA = "kazang-cli/1.0 (Lesaka VAS API client)"

PATHS = [
    # -- function names as they appear in the decompile (most are NOT paths) --
    "productMenu",
    "getBalance",
    "executeProduct",
    "getLoadFundsCategory",
    "getLinkedAccountList",
    "pullFunds",
    "getBusLocations",
    "getBusTrips",
    "getBusTripSummary",
    "playLottoZambia",
    # -- literal @POST values recovered from the smali decode
    #    (/root/kazang_extract_endpoints.py) - read-only / non-mutating only --
    "travel/bus/getBusLocations",
    "travel/bus/getBusTrips",
    "travel/bus/getBusTripSummary",
    "accountHistory",
    "journalEntryDetails",
    "getLinkedAccountHistory",
    "transactionHistoryQuery",
    "getMyProfile",
    "echo-service",
    "zzz_no_such_path_control",
]

BODY = {
    "session_uuid": "00000000-0000-0000-0000-000000000000",
    "operator": "endpoint-probe",
    "request_reference": int(time.time() * 1000),
}


def probe(path: str, timeout: int = 25):
    url = BASE + path
    raw = json.dumps(BODY).encode()
    req = urllib.request.Request(
        url, data=raw, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": UA},
    )
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            return r.status, r.read(400).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read(400).decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001 - transport failure is a result, not a crash
        return None, f"{type(e).__name__}: {e}"


def main() -> int:
    print(f"base={BASE}")
    print(f"body={json.dumps(BODY)}\n")
    rows = []
    for p in PATHS:
        code, body = probe(p)
        one_line = " ".join(body.split())[:180]
        rows.append((p, code, one_line))
        print(f"{p:32s} HTTP {code}  {one_line}")
    print("\n== summary ==")
    for p, code, b in rows:
        verdict = "?"
        if code is None:
            verdict = "TRANSPORT_ERROR"
        elif code == 404:
            verdict = "PATH_ABSENT"
        elif code in (200, 400, 401, 403, 405, 500):
            verdict = "PATH_EXISTS" if "zzz_no_such" not in p else "control"
        print(f"{p:32s} {code}  {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
