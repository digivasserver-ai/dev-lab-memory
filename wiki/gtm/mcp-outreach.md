# Outreach kit — MCP server audits

Prepared 2026-10-06. Copy is ready to post; the bracketed fields are the only
things you must fill in. Source brief: `service-brief.md`. Method:
`/root/mcp-audit-toolkit/docs/METHODOLOGY.md`.

## Why this and not bounties

The MCP market has a budgeted problem and no mature audit tooling. Measured
2026: 97M+ monthly MCP downloads, ~82% of servers vulnerable to path traversal,
only ~8.5% using OAuth, 14 CVEs during 2026, 200k+ exposed server instances.
Buyers here are companies with compliance obligations and a procurement
process, which means real invoices. Bounty platforms pay $20–$200; this pays
$250–$2,000 per engagement.

## Channel 1 — modelcontextprotocol GitHub Discussions

Read this out loud before posting: the server maintainers are your buyers, and
the Discussion board is the one place they self-identify. Do not drop a link.
Answer a question first, offer the audit second.

    Quick offer, since it comes up here often: if you maintain an MCP server
    and want an independent check before your users find the problems, I do
    fixed-scope audits — every advertised tool actually invoked, each tool's
    schema cross-checked against the signature its dispatcher calls, and a
    credential-exposure scan. Findings first, with a reproduction command for
    each one. Two open examples against a community SUSE server: 3 of 22 tools
    raised TypeError on every call, 6 more degraded to "command not found" on
    the target platform, and the server's own health check reported itself
    healthy throughout. Toolkit and methodology are MIT:
    github.com/digivasserver-ai/mcp-audit-toolkit

Rules for this channel: no link dropping, no DM pitching, one post, then answer
questions in public. If a maintainer asks for a free audit, do it and publish
the report — that is the marketing.

## Channel 2 — server maintainers, directly

Highest conversion, lowest volume. Trigger is a public defect, not a cold email:
a failing tool call in their repo's own issue, a wrong-distro path, a missing
binary, a credential in a log. Reply with the fix as a PR *and* offer the wider
audit in the same message. Credit the fix in the report.

Never run an audit against a server without telling its owner. That is exactly
the behaviour that got Google's OSS bounty frozen on 2026-10-01 and curl's
HackerOne programme ended in early 2026 — an entire market closed because
uninvited automated findings were treated as hostile. Consent first, always.

## Channel 3 — resellers and integrators (repeatable B2B, no competition here)

The biggest untapped line. Companies reselling Copilot Studio, Azure AI Foundry
and Microsoft 365 agents need MCP audits they cannot staff: they have the
customer relationship and none of the tooling.

    Subject: white-label MCP audit capacity for your AI agent deployments
    [Reseller name],

    Your customers are shipping MCP-connected agents. When one of those
    servers mis-wires a tool, you find out from their incident channel, not
    from QA — the server's own health check reports green.

    I run fixed-scope MCP server audits: every advertised tool invoked the way
    a real client calls it, schema cross-checked against the dispatcher
    signature, credential-exposure scan. Fixed scope, findings report, five
    business days, reproduction command per finding, optional PRs with
    regression tests. You can resell it under your brand, or refer and let me
    bill the end customer.

    Evidence: github.com/digivasserver-ai/mcp-audit-toolkit (MIT, with the
    written methodology) and three merged-style upstream PRs with regression
    tests against a live community server.

Log every send to `/root/dev-lab-memory/INBOX.md`. Referral economics are worth
agreeing before the first referral: 15–20% is normal for white-label security
work, and it costs you nothing on work you would otherwise not win.

## Channel 4 — inbound routing

Add a `SECURITY.md` disclosure route to `mcp-audit-toolkit` so a maintainer who
finds your address has somewhere to send a report. It also makes the toolkit
look operated rather than abandoned, which is half of what a funder reads.

## The sample report is the actual sales asset

One redacted report, published, beats every paragraph above. Required sections,
in this order — findings first, opinions last:

1. Executive summary: N tools advertised, N callable, N broken.
2. Findings table: id, severity, tool, symptom, reproduction command.
3. Per-tool matrix: advertised / callable / verdict.
4. Credential scan result: PUBLISHED / LOCAL / CLEAN, values never printed.
5. What was *not* checked, and why — the honesty section is what separates an
   audit from a scare, and it is the reason maintainers forward the report.

A tool that always throws is a bug. Do not inflate it into a CVE. That rule is
the reason your work gets forwarded instead of disputed, and it is the same
position the SUSE MCP maintainers took seriously.