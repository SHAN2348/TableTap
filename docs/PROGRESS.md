# TableTap: Progress

Last updated: 2026-12-12 (end of session)

## Resume here (2026-12-13)

1. Done 2026-12-14: the three payment files and this progress file are pushed in commit `8b78610`. Run `git status` locally. It should be clean, except an accidental untracked file named `"ervice requests, and checkout (WIP)•`. Delete that file if it is still there.
2. Done 2026-12-14 (not yet committed): closed-bill handling. `/api/tables/me` returns the latest session with `session_status`. Tracker shows "Bill paid. Thank you." and hides Pay and service buttons. Cart shows "This bill is closed" and blocks sending. Verified in the browser: paid order stays on the tracker.
3. Done 2026-12-14 (not yet committed): duplicate webhook returns 200 (`ignored: payment id already used` or `ignored: already final`) instead of 500. 34 tests pass.
4. Commit and push: `backend/app/api/routes/tables.py`, `backend/app/services/payment_webhook.py`, `frontend/src/pages/OrderTracker.jsx`, `frontend/src/pages/Cart.jsx`, `docs/PROGRESS.md`. Then open the pull request for the branch and merge to `main`.

## Where we are

| Module | Status |
|---|---|
| 1–6 | Complete |
| 7: table PIN, menu page | Complete (backend and frontend) |
| 8: cart, order tracker, service buttons, checkout | Backend complete. Frontend cart, tracker, and service buttons verified by the user. Online checkout works end to end in the sandbox, with the known issues listed below. |
| 9: kitchen display | Not started |
| 10: owner dashboard | Not started |
| 11: fixes and deployment | Not started |
| 12: end-to-end test | Not started |

## Git

- Branch `module-8-cart-tracker` pushed to GitHub. First commit: `eda429b` ("Module 8: cart, order tracker, service requests, and checkout (WIP)").
- Checked on GitHub 2026-12-14 (branch head is still `eda429b`):
  - On GitHub: `backend/app/api/routes/payments.py` (fixed route), `backend/app/services/cashfree.py` (return_url), lint fixes in `Menu.jsx`, `Cart.jsx`, `OrderTracker.jsx`, `CartContext.jsx`, `useCart.js`, `cartState.js`.
  - Now on GitHub (commit `8b78610`, pushed 2026-12-14): `backend/scripts/send_test_webhook.py` (unique `TEST-` payment ID), `frontend/src/components/PayBill.jsx` (phone input), `frontend/src/api.js` (`startOnlinePayment` sends `customer_phone`), and `docs/PROGRESS.md`.
- Open a pull request for the branch once the known issues below are fixed.

## Verified

- Backend tests: 34 passed (`pytest -v`).
- Cart: add, +/−, totals, persisted in the tab's sessionStorage.
- Send to kitchen: order created (session 11).
- Service buttons (water, clean table, call waiter): show "Requested ✓".
- Online payment: `POST /api/sessions/11/payments/online` returns 201. Cashfree sandbox QR payment succeeded.
- Webhook (test script): payment 3 (₹230) moved to `completed` with a `TEST-` payment ID.

## Known issues (not fixed yet)

1. **Paid bill disappears from the customer's screen.** After payment, `/api/tables/me` returns `session_id: null`, so the tracker shows "No orders yet". The orders are still in the database. Fix approach approved (see Resume here).
2. **Duplicate webhook returns 500.** A repeat event for the same gateway payment ID hits the unique constraint. It should return 200 with a "duplicate" outcome, because Cashfree retries on 500.
3. **Pay button shows on closed bills.** Hide it once the session is not active (fixed with item 1).
4. **Abandoned payment blocks the bill.** If a customer leaves the Cashfree page, the payment stays `pending` and blocks new payments for that bill. Needs an expire or cancel path (Module 10).
5. **Return page not confirmed.** The Cashfree `return_url` is now `FRONTEND_URL/payment-result?order_id=...` (default `http://localhost:5173`). The user has not yet confirmed that the "Thank you" page appears after payment.
6. **Lint warnings.** Fixes were sent (`cartState.js`, `useCart.js`, lazy error state in the pages). Not yet confirmed as applied.
7. **Kitchen login has no lockout; gateway timeout can leave a paid bill open.** Agreed to fix at the start of Module 11.

## Decisions

- Money stored as integer paise. Converted to rupees only at the Cashfree boundary.
- The server computes every total, including the payment amount. The browser never sends an amount.
- Table session states: `active`, `cash_pending`, `closed`. Orders and payments need an active session.
- Cashfree sandbox only. Razorpay was dropped because its signup required a PAN.
- Table PIN and owner password hashed with Argon2. Five wrong attempts lock for 15 minutes.
- Frontend polls orders every 5 seconds. Live updates come with the kitchen display in Module 9.

## Test data (must change before deployment)

- Restaurant 1, table T1, PIN `1234` (test value).
- Payments: 1 failed (gateway 401 test), 2 completed (test ID `999000111`), 3 completed (test ID `TEST-daae40fde877`).
- Sessions: 11 (paid, closed).

## Local setup reminders

- `backend\.env` and `frontend\.env` are git-ignored. Never commit or paste secrets.
- Frontend `.env`: `VITE_API_URL=http://127.0.0.1:8000/api`. Vite reads it only at startup.
- Schema changes are applied by hand in Neon (no Alembic yet). `create_all` does not add columns.
- Test a payment webhook locally with `python -m scripts.send_test_webhook <gateway_order_id> <amount_rupees> SUCCESS` from `backend`. Amount is in rupees (paise ÷ 100).

## Housekeeping (later)

- Delete unused `backend\app\core\auth_deps.py`.
- Delete Vite starter leftovers in `frontend\`: `App.css`, `assets\hero.png`, `assets\react.svg`, `assets\vite.svg`, `README.md`.
- Add Alembic before deployment.
- Decide Telugu and Hindi dish name fields before the owner dashboard. Currently one local name (`name_local`).

## Next steps after the closed-bill fix

1. Finish Module 8: open the pull request and merge to `main`.
2. Module 9: kitchen display with live updates, service-request alerts, status buttons, reconnect and catch-up.
3. Module 10: owner dashboard, including cash close and stuck-payment cancel.
4. Module 11: kitchen lockout, gateway timeout, CORS for the Vercel address, deploy to Render and Vercel, UptimeRobot.
5. Module 12: end-to-end test.

## Session log

- 2026-12-12: Module 8 backend and frontend written. Cart, tracker, and service buttons verified. Cashfree sandbox payment verified end to end with the test webhook. Found and recorded the closed-bill and duplicate-webhook issues above. Branch pushed. Closed-bill fix approach approved; work resumes 2026-12-13.
