# TableTap: Progress

Last updated: 2026-12-14 (end of session)

## Resume here (next session)

1. On your PC: `git switch main`, then `git pull`. Local `main` should match GitHub (`3e8e171`).
2. Start Module 10: owner dashboard. Plan:
   - Protect owner routes with the admin token (`app/core/auth_deps.py` is the starting point).
   - Floor map and table status, QR generator (each QR points to `/t/<qr_token>`), menu manager.
   - Cash payment flow: a table goes to `cash_pending`, staff marks it paid and closes the bill.
   - Stuck payments: cancel or expire a `pending` payment so the bill is unblocked.
   - Analytics: simple daily totals.
   Before writing code, read the current admin login and table routes on `main` so the work builds on them.
3. Housekeeping items are listed at the bottom. Do them when convenient, not as a blocker.

## Where we are

| Module | Status |
|---|---|
| 1–6 | Complete |
| 7: table PIN, menu page | Complete (PR merged earlier) |
| 8: cart, tracker, service buttons, online payment | Complete. PR #2 merged (`49ecd8f`) |
| 9: kitchen login, live board, service requests, reconnect | Complete. PR #3 merged (`3e8e171`) |
| 10: owner dashboard | Not started (next) |
| 11: fixes and deployment | Not started |
| 12: end-to-end test | Not started |

## Git

- `main` is the source of truth. Each module is a branch, merged through a pull request.
- Merged: PR #1 (Module 6 review fixes), PR #2 (Module 8), PR #3 (Module 9), PR #4 (kitchen lint fix).
- Commit messages have no attribution lines.

## Verified

- Backend tests: 34 passed (`pytest -v`).
- Customer: PIN unlock, menu, cart, send to kitchen, tracker status steps, service buttons.
- Online payment: Cashfree sandbox payment created (201). Test webhook completes the payment and closes the bill. A repeated webhook returns 200.
- Paid bill stays visible on the tracker after payment. Closed bills refuse new orders.
- Kitchen: login, live board with table numbers, Start cooking and Mark served, service requests with Done, reconnect with catch-up.

## Known limits (open)

1. Abandoned Cashfree payment stays `pending` and blocks the bill. Needs cancel or expiry (Module 10).
2. Real Cashfree webhooks need a public address. Payments are simulated locally with the test script.
3. Kitchen board fetches the full list on each refresh. Fine for one restaurant. Later: keep a last-seen id.
4. WebSocket manager is in memory: works for one server process only.
5. WebSocket token is in the URL. Kitchen tokens last 12 hours. Never log URLs in production.
6. Kitchen login has no lockout yet. Planned for Module 11.
7. Gateway timeout can leave a paid bill open. Planned for Module 11.
8. Cashfree `return_url` on the "Thank you" page is not yet confirmed end to end in the browser.

## Decisions

- Money stored as integer paise. Converted to rupees only at the Cashfree boundary.
- The server computes every total, including the payment amount. The browser never sends an amount.
- Table session states: `active`, `cash_pending`, `closed`. Orders and payments need an active session. A new unlock after a paid bill opens a new bill.
- Cashfree sandbox only. Razorpay was dropped because its signup required a PAN.
- Table PIN and owner password hashed with Argon2. Five wrong attempts lock for 15 minutes.
- Frontend polls the customer tracker every 5 seconds. The kitchen board uses WebSocket events plus a full refresh.
- Session tokens are kept in sessionStorage, so each browser tab has its own login.

## Test data (clear before deployment)

- Restaurant 1, table T1, PIN `1234`, QR URL `http://localhost:5173/t/test-token-t1`.
- Sessions 1, 11, 15 (paid or open test bills). Orders in those sessions can be set to served with:
  `UPDATE orders SET kitchen_status = 'served' WHERE session_id IN (1, 11, 15);`
- Payments: 1 failed (gateway 401 test), 2 completed (test ID `999000111`), 3 completed (test ID `TEST-daae40fde877`), 4 completed (`TEST-` ID, ₹100).

## Local setup reminders

- `backend\.env` and `frontend\.env` are git-ignored. Never commit or paste secrets.
- Frontend `.env`: `VITE_API_URL=http://127.0.0.1:8000/api`. Vite reads it only at startup.
- Schema changes are applied by hand in Neon (no Alembic yet). `create_all` does not add columns.
- Test a payment webhook locally: `python -m scripts.send_test_webhook <gateway_order_id> <amount_rupees> SUCCESS` from `backend`. Amount is in rupees (paise ÷ 100).
- Run the server: `uvicorn app.main:app --reload` from `backend`. Open `http://127.0.0.1:8000/docs`.

## Housekeeping (later)

- Delete unused `backend\app\core\auth_deps.py` (or use it in Module 10).
- Delete Vite starter leftovers in `frontend\`: `App.css`, `assets\hero.png`, `assets\react.svg`, `assets\vite.svg`, `README.md`.
- Add Alembic before deployment.
- Decide Telugu and Hindi dish name fields before the owner dashboard. Currently one local name (`name_local`).
- Change the test table PIN, and clear test data, before deployment.
- Add a test for the payment ID clash case in the webhook.

## Session log

- 2026-12-12: Module 8 backend and frontend written. Cashfree sandbox payment verified end to end. Closed-bill and duplicate-webhook issues found.
- 2026-12-14: Module 8 finished and merged (PR #2). Paid bill stays visible; closed bills refuse orders; duplicate webhook returns 200. Module 9 built and merged (PR #3): kitchen login, live board, service requests, reconnect. PR #4 fixed a kitchen lint warning. Next: Module 10.
