#!/usr/bin/env python3
"""Extract the Retrofit verb+path table from the smali decode of net.kazang.phoenix.

WHY smali and not jadx: jadx's tree for this APK emitted only 103 files under
`net/kazang` and dropped every `Retrofit*Service` class, which is where the
`@POST` path literals live. apktool keeps every class, so the annotations are
readable. Verified 2026-11-20.

Output: one line per interface method, TSV
  interface<TAB>method<TAB>HTTP verb<TAB>path
"""
import os
import re
import sys

ROOT = "/tmp/kz_smali"
VERBS = ("POST", "GET", "PUT", "DELETE", "PATCH")

method_re = re.compile(r"^\.method\s+(?:public\s+|private\s+|protected\s+)?(?:abstract\s+)?(\w+)\(")
verb_re = re.compile(r"retrofit2/http/(%s);" % "|".join(VERBS))
value_re = re.compile(r'^\s+value\s*=\s*"(.*)"\s*$')


def parse(path: str):
    iface = os.path.basename(path)[:-6]
    cur_method = None
    out = []
    pending_verb = None
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    except OSError as e:
        print(f"# unreadable {path}: {e}", file=sys.stderr)
        return out
    for line in lines:
        m = method_re.match(line)
        if m:
            cur_method = m.group(1)
            pending_verb = None
            continue
        if line.startswith(".end method"):
            cur_method = None
            pending_verb = None
            continue
        v = verb_re.search(line)
        if v:
            pending_verb = v.group(1)
            continue
        if pending_verb and line.strip().startswith("value"):
            vm = value_re.match(line)
            if vm and cur_method:
                out.append((iface, cur_method, pending_verb, vm.group(1)))
            pending_verb = None
    return out


def main() -> int:
    rows = []
    for dirpath, _dirnames, filenames in os.walk(ROOT):
        for fn in filenames:
            if not fn.endswith(".smali"):
                continue
            p = os.path.join(dirpath, fn)
            try:
                text = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            # Do NOT probe only the head of the file: the smart-tap interface has ~40
            # import lines before its first annotation, and a 4000-char head check
            # silently dropped all 10 of its methods (caught 2026-11-20).
            if "retrofit2/http/" not in text:
                continue
            rows.extend(parse(p))
    rows.sort(key=lambda r: (r[0], r[1]))
    print("interface\tmethod\tverb\tpath")
    for r in rows:
        print("\t".join(r))
    print(f"\n# {len(rows)} annotated methods across {len({r[0] for r in rows})} interfaces", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
