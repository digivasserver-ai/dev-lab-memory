# Scrapy in the proot — installed 2026-11-28

**VERIFIED** by installing, printing `scrapy version -v`, and running a spider against a local
`file://` page. No external site was contacted in the smoke test.

| item | value |
|---|---|
| interpreter | uv CPython 3.10.21 at `/root/venvs/scrapy/bin/python` |
| venv | `/root/venvs/scrapy` (created with `/root/bin/python3 -m venv`) |
| command | `/root/bin/scrapy` → symlink to the venv binary (`PATH` already includes `/root/bin`) |
| Scrapy | 2.19.0 (Twisted 26.10.0, lxml 6.2.0, parsel 1.12.1, cryptography 50.0.2) |
| install | `pip install --no-cache-dir scrapy` — all aarch64 wheels, no compilation, rc=0 |

Smoke test (local file, zero network): `/tmp/opencode/scrapy_test.html` +
`/tmp/opencode/scrapy_smoke.py`, run as
`scrapy runspider /tmp/opencode/scrapy_smoke.py -s LOG_LEVEL=ERROR -s ROBOTSTXT_OBEY=False`
from `/tmp/opencode`. Output: title, `<h1>` and `p.note` extracted correctly, rc=0.

**Boundaries:** no credentials, tokens, customer data or PII in a crawl; Rule 13 — generic product
names only to customers. For external sites obey `robots.txt` and use bounded, polite settings
(`CLOSESPIDER_PAGECOUNT`, `DOWNLOAD_DELAY`) rather than an unbounded crawl. Shell wrappers must
start with `trap '' 36` (F-010) — pip installs and spiders spawn many short-lived processes.

Not Android-hosted: Scrapy runs in the Linux proot on the phone, not as an Android app.
