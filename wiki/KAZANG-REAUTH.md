# Kazang re-auth runbook — the single owner-gated unlock (built 2026-11-17)

## The blocker, precisely
- `/root/bin/kazang session` → `operator 8089747082`, `balance 0.01`, `status` empty.
- Direct `productMenu` call returns HTTP 200 with **`response_code 8: "Session expired. Please log in again"`**.
- The CLI used to ignore `response_code`, so `kazang menu` misleadingly showed "0 products" (looked like a catalog problem, actually an auth problem). **FIXED 2026-11-17** (`check_response()` in `/root/bin/kazang`, backup `kazang.bak-20261117-sessioncode`): `kazang menu` now exits 1 with the real error. VERIFIED.
- Credentials are **not** in durable records: they were pasted in a past session and the only surviving artifact, `/root/.config/kazang/session.json` (mode 600), holds `session_uuid`/`session_id`/`operator`/`balance`/`logged_in_at` — **no password**. Searches of `opencode.db` (`session_message`, `part`, `message`, `session_part`) and `opencode.log` found no usable login command (the one regex hit was prose, not a command). INCONCLUSIVE, not "credentials don't exist" — they exist in a transient context that is no longer retrievable. This is an **OWNER GATE**, not an engineering task.

## The 4 owner steps (use the secure helper — do not paste creds in chat)
Anything pasted in chat is kept in `opencode.db` / `opencode.log` while opencode runs, so do **not** type the password into the WhatsApp or TUI conversation. Use the local file path instead:

```bash
printf 'KAZ_USER=<username>\nKAZ_OPERATOR=<operator>\nKAZ_PASSWORD=<password>\n' \
  > /root/.config/kazang/creds.env
chmod 600 /root/.config/kazang/creds.env
/root/kazang_reauth.sh
rm -f /root/.config/kazang/creds.env
```

`/root/kazang_reauth.sh` sources the file, calls `kazang login <user> <operator> <password>` (the exact CLI syntax, VERIFIED from source at line 112), then verifies with `kazang menu`. It fails safely if the file is missing (VERIFIED rc=1). `chmod` is not enforced in this proot, so treat the file as disposable and delete it immediately.

## Definition of done (verify, never assume)
1. `kazang menu` prints `products: N` with N > 0 and a non-empty balance — rc=0.
2. Confirm the catalog actually contains the held product families (betting/betting-voucher, 1Voucher).
3. **Do NOT process the held R30 betting order or the R4 1Voucher order without explicit owner go** — betting is rule 14 (18+ / responsible-gambling / non-refundable) and every buy/loadfunds is an owner-gated spend. Re-auth restores *capability*, not permission.
4. Record the verification in PLAYBOOK as `VERIFIED <date>` with the `kazang menu` head output (product count only — never the credentials). DONE 2026-11-17: see PLAYBOOK "Ozow -> Kazang wallet funding method RE and CLI fix" (248 products, 19 categories, `VERIFIED 2026-11-17`). Also documents the two-call `loadfunds` funding flow (product 20066, `msisdn`, rands x100, `requestPaymentURLConfirm`) — note this SMSes a real payment link to the target number, so a real client number+amount is owner-gated.

## Why fulfilment is step 1 of everything
Awareness before fulfilment burns the "my friend" trust the whole brand rests on. See `wiki/THE-DIGIVAS-SALES-STORY.md` and `wiki/BRAND-AWARENESS-AND-CONTENT.md` §2. The WhatsApp contact 34283234304034 is a **practice demo** until this is closed.
