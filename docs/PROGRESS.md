# TableTap: Progress

Last updated: 2026-12-25 (after PR #8)

## Resume here (next session)

1. On your PC: `git switch main`, then `git pull`. Local `main` should match GitHub (`c7157f7` or later).
2. Finish Module 10 with two items:
   - Owner menu manager UI on `/api/owner/menu`: list dishes, add a dish, change a price, toggle sold-out.
   - Printable QR sheet for all tables (QR codes already show on the floor map).
3. Then update `docs\PROGRESS.md` and `docs\PROJECT.md` (done in this file).
4. Module 11 (deployment) and Module 12 (end-to-end test) after that. Housekeeping items are at the bottom.

## Where we are

| Module | Status |
|---|---|
| 1–7 | Complete |
| 8: cart, tracker, service buttons, online payment | Complete. PR #2 merged (`49ecd8f`) |
| 9: kitchen login, live board, service requests, reconnect | Complete. PR #3 merged (`3e8e171`), PR #4 lint fix (`8844cdc`) |
| 10: owner dashboard | Backend complete. Owner screen complete. Menu manager UI and printable QR sheet still to do |
| 11: fixes and deployment | Not started |
| 12: end-to-end test | Not started |

### Module 10 parts

| Part | What | PR | Merge commit |
|---|---|---|---|
| 1 | Owner floor view, cash close, cancel stuck online payment, late payment completes an open bill | #5 | `3dec349` |
| 2 | Owner menu manager API (`/api/owner/menu`) | #6 | `4177537` |
| 3 | Daily payment summary (`/api/owner/summary`, IST day) | #7 | `aee0f0b` |
| 4 | Owner screen: login, floor map, QR codes, cash close, cancel payment, daily totals | #8 | `c7157f7` |
| 5 | Owner menu manager UI | next | |
| 6 | Printable QR sheet | next | |

## Git

- `main` is the source of truth. Each module or slice is a branch, merged through a pull request.
- Merged: PR #1 (Module 6 review fixes), PR #2 (Module 8), PR #3 (Module 9), PR #4 (kitchen lint fix), PR #5 (Module 10 part 1), PR #6 (part 2), PR #7 (part 3), PR #8 (part 4).
- Commit messages have no attribution lines.

## Verified

- Backend tests: 34 passed (`pytest -v`).
- Customer: PIN unlock, menu, cart, send to kitchen, tracker status steps, service buttons.
- Online payment: Cashfree sandbox payment created (201). Test webhook completes the payment and closes the bill. A repeated webhook returns 200.
- Paid bill stays visible on the tracker after payment. Closed bills refuse new orders.
- Kitchen: login, live board with table numbers, Start cooking and Mark served, service requests with Done, reconnect with catch-up.
- Owner (2026-12-25, checked in the browser):
  - Floor map shows an open bill total and a table turning Occupied.
  - "Mark cash paid and close" closes the bill and the table becomes Available.
  - A pending online payment shows "Cancel waiting online payment". Cancelling sets the payment to `failed`.
- Owner menu manager: list, create, change price (customer menu updated after refresh), hide and restore a dish.
- Daily summary: matched Neon totals for 2026-12-14 (₹300: online ₹200, cash ₹100, 3 bills). Yesterday showed zero.

## Known limits (open)

1. An abandoned Cashfree payment stays `pending` and blocks cash close until the owner cancels it. Automatic expiry is not built.
2. Real Cashfree webhooks need a public address. Payments are simulated locally with the test script.
3. Kitchen board fetches the full list on each refresh. Fine for one restaurant. Later: keep a last-seen id.
4. WebSocket manager is in memory: works for one server process only.
5. WebSocket token is in the URL. Kitchen tokens last 12 hours. Never log URLs in production.
6. Kitchen login has no lockout yet. Planned for Module 11.
7. Gateway timeout can leave a paid bill open (a timeout marks the payment `failed` today). Planned for Module 11: leave it `pending`.
8. Cashfree `return_url` on the "Thank you" page is not yet confirmed end to end in the browser.
9. The QR codes point to the address the owner opens the dashboard on. Locally that is `localhost`, so a phone can scan them only after deployment.

## Decisions

- Money stored as integer paise. Converted to rupees only at the Cashfree boundary.
- The server computes every total, including the payment amount. The browser never sends an amount.
- Table session states: `active`, `cash_pending`, `closed`. Orders and payments need an active session. A new unlock after a paid bill opens a new bill.
- Cashfree sandbox only. Razorpay was dropped because its signup required a PAN.
- Table PIN and owner password hashed with Argon2. Five wrong attempts lock for 15 minutes.
- Owner routes require the admin token (`require_admin`, using `app/core/auth_deps.py`). Every owner route is scoped to the owner's restaurant.
- Owner floor map returns each table's QR token and the id of any waiting online payment, so the screen can build QR codes and cancel buttons.
- Frontend polls the customer tracker every 5 seconds. The kitchen board uses WebSocket events plus a full refresh. The owner screen refreshes every 10 seconds.
- Session tokens are kept in sessionStorage, so each browser tab has its own login.
- Daily totals use the Indian calendar day (IST, UTC+05:30), fixed offset.

## Test data (clear before deployment)

- Restaurant 1, table T1, PIN `1234`, QR URL `http://localhost:5173/t/test-token-t1`.
- Sessions 1, 11, 15, 18, 21 (paid, closed or open test bills). Orders in those sessions can be set to served with:
  `UPDATE orders SET kitchen_status = 'served' WHERE session_id IN (1, 11, 15);`
- Payments: 1 failed (gateway 401 test), 2 completed (test ID `999000111`), 3 completed (test ID `TEST-daae40fde877`), 4 completed (`TEST-` ID, ₹100), 5 and 6 completed (₹100 each, 2026-12-14). Later manual checks added a cash payment and a cancelled online payment.

## Local setup reminders

- `backend\.env` and `frontend\.env` are git-ignored. Never commit or paste secrets.
- Frontend `.env`: `VITE_API_URL=http://127.0.0.1:8000/api`. Vite reads it only at startup.
- Frontend dependency added in Module 10: `qrcode.react` (QR codes on the owner floor map).
- Schema changes are applied by hand in Neon (no Alembic yet). `create_all` does not add columns.
- Test a payment webhook locally: `python -m scripts.send_test_webhook <gateway_order_id> <amount_rupees> SUCCESS` from `backend`. Amount is in rupees (paise ÷ 100).
- Run the server: `uvicorn app.main:app --reload` from `backend`. Open `http://127.0.0.1:8000/docs`.
- Run the frontend: `npm run dev` from `frontend`. Owner login: `http://localhost:5173/owner/login`.

## Housekeeping (later)

- Delete Vite starter leftovers in `frontend\`: `App.css`, `assets\hero.png`, `assets\react.svg`, `assets\vite.svg`, `README.md`.
- Add Alembic before deployment.
- Decide Telugu and Hindi dish name fields. Currently one local name (`name_local`).
- Change the test table PIN, and clear test data, before deployment.
- Add a test for the payment ID clash case in the webhook.
- Add tests for the owner routes (floor, cash close, cancel, summary, menu).
- Seed script for a demo restaurant, tables and menu.

## Session log

- 2026-12-12: Module 8 backend and frontend written. Cashfree sandbox payment verified end to end. Closed-bill and duplicate-webhook issues found.
- 2026-12-14: Module 8 finished and merged (PR #2). Paid bill stays visible; closed bills refuse orders; duplicate webhook returns 200. Module 9 built and merged (PR #3): kitchen login, live board, service requests, reconnect. PR #4 fixed a kitchen lint warning.
- 2026-12-14: Module 10 part 1 (PR #5), part 2 menu manager (PR #6), part 3 daily summary (PR #7) merged.
- 2026-12-25: Module 10 part 4 owner screen merged (PR #8). All four owner checks passed: cash close, cancel waiting payment, table status changes, QR URL. Next: owner menu manager UI, printable QR sheet.
