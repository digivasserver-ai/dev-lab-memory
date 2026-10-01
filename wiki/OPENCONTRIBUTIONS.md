# openSUSE `User:` profile — draft (not yet published)

**Status: draft, nothing registered.** Publishing requires your own browser session: an account on `en.opensuse.org`, accepting the openSUSE Guiding Principles, and email confirmation. I did not register an account on your behalf — that needs your credentials and your agreement to the principles.

**Why this page matters more than any marketing.** The openSUSE Membership process states plainly that the membership team "has no tooling at all to verify contributions" and asks contributors to supply a detailed, linked list of contributions, with a time component. This page *is* that list. It is not promotion; it is the one input their process cannot fetch itself.

Once you have an account, create `https://en.opensuse.org/index.php?title=User:<YOUR_OPENID>` with the content below, adjusted to your real openID. Keep it updated as you contribute.

---

## Suggested content

```
== About ==
SRE / platform engineer. Interested in SUSE tooling, automation and the
packaging ecosystem. Contributes bug fixes and MCP tooling audits.

== Contributions ==

=== Code ===
* MCP server audit and fixes — chrisjohntapp/suse-mcp (community MCP server for the
  SUSE/openSUSE ecosystem, exposes zypper/OBS/wiki tools to AI clients):
  - https://github.com/chrisjohntapp/suse-mcp/pull/1 — correct distro paths
    (/etc/zypp/zypper.conf instead of the Fedora /etc/zypper/ path) and merge the
    real RPM macro sources with host-arch detection
  - https://github.com/chrisjohntapp/suse-mcp/pull/2 — repair tool dispatch wired to
    mismatched function signatures; three tools raised TypeError on every call
  - https://github.com/chrisjohntapp/suse-mcp/pull/3 — command detection via
    shutil.which instead of the external `which` binary, which minimal images lack
  Each PR ships a fix plus regression tests written red first (23 tests total;
  suite 253 passing, 1 pre-existing upstream failure).

=== Tooling ===
* https://github.com/digivasserver-ai/mcp-audit-toolkit — MIT-licensed toolkit for
  auditing MCP servers: fingerprint-based credential leak scanner (classifies leaks
  as PUBLISHED / LOCAL / CLEAN across git objects, SQLite and archives) and a stdio
  health probe. Written after finding the class of defects above in the wild.

=== Environment ===
Works primarily in aarch64 openSUSE Tumbleweed, including a proot container with no
systemd, no display server and a reduced userland — which is where most
"works on my machine" defects surface.

== Tools ==
* zypper, rpm, OBS, distrobuilder
* Python (uv, packaging), shell, Git, SQLite
* MCP protocol / stdio clients

== Contact ==
* GitHub: https://github.com/digivasserver-ai
```

## Rules to respect when you actually do this

1. **Only list what exists.** Every claim above is verifiable by URL. Do not add aspirations to this page.
2. **Keep it current.** A stale list is worse than a short one; the membership team asks for sustained involvement, so add each contribution as you make it.
3. **No self-promotion language.** "Fixed three bugs in" — not "I'm an expert in MCP". Volunteer communities read the difference immediately.
4. **Engage where the work is.** After posting, actually show up in the mailing lists/IRC/Bugzilla for the areas you touch. Being noticed in volunteer projects comes from co-presence, not from a profile page.
5. **Do not mention this plan to anyone.** Let the page do its job when someone asks for it. That is the quiet path, and it is the one that works.

## If you later want the SUSE-ecosystem inventory

`wiki/OPENSUSE-MCP-LANDSCAPE.md` in this repo holds an independent inventory of MCP work in the SUSE ecosystem — official Multi-Linux Manager MCP, the SLES 16 MCP host, and the community server. It was removed from the public toolkit at your request and has **not** been sent to anyone. It contains no endorsement claim and cites public sources. Use it only if you decide to, privately, and only if you are comfortable with the attribution. Leaving it parked is a perfectly good decision.
