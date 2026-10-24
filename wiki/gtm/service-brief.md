# MCP Server Audit — Service Brief (DRAFT — not published; user approval required)

Are the MCP tools your AI agent depends on actually working — and is anything leaking?

## What this is

A fixed-scope audit of one MCP (Model Context Protocol) server, performed the way a real
client uses it. We call every advertised tool, verify it does what its schema promises,
check the environment it runs on, and scan for exposed credentials. Findings first;
opinions second.

## Who it is for

Teams shipping or deploying MCP servers — Azure AI Foundry, Microsoft 365 / Graph,
Copilot Studio, or any stdio/HTTP MCP server — who want an independent check before
their customers find the problems.

## What you get

- Findings report (PDF): every advertised tool, call result, verdict
- Prioritized fix list, each with a reproduction command
- Optional: pull requests with fixes and regression tests
- 30-minute walkthrough call

## The checks

| # | check | what failure looks like |
|---|---|---|
| 1 | Tool health: every advertised tool is actually callable | tools raising `TypeError` on every call |
| 2 | Schema vs implementation | declared parameters the handler never accepts |
| 3 | Platform path drift | paths from the wrong Linux distribution (e.g. Fedora paths on openSUSE) |
| 4 | Dependency reality | tools shelling out to binaries that are not installed |
| 5 | Secret exposure | credentials present in git history, logs, SQLite DBs, archives |

## How it runs

1. You provide read-only access to the server (or a copy) and its intended environment.
2. We probe all tools over stdio/HTTP exactly as a client would.
3. Static cross-check of tool schemas against handler signatures.
4. Filesystem/commands validated against the real target OS.
5. Credential fingerprint scan (values never printed, sha256 only).
6. Report delivered within 5 business days.

## Pricing

Adaptable per scope — no fixed list.
- Pilot audit: from $250
- Standard (one server): from $750
- Deep (multi-server + CI integration): from $2,000
- Microsoft Marketplace customers: transacted via Private Offer (custom terms)
- Direct: PayPal (USD) or invoice

## Why this team

- Digivas Software — registered South African business
- Public toolkit + methodology: github.com/digivasserver-ai/mcp-audit-toolkit
- Three upstream pull requests with fixes and regression tests against a live MCP server
- Correctness-first: bugs are reported as bugs, not inflated into vulnerabilities

## Contact

digivas.server@gmail.com — send the server repo or endpoint and we will scope it in one reply.
