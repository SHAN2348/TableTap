# TableTap: Progress Log

Last updated: 2026-12-12 (session 4, end of day)

---

## Project at a glance

- **Name:** TableTap (formerly DineQR)
- **Purpose:** QR-based self-ordering and table payments for small restaurants
- **Repository:** `https://github.com/SHAN2348/TableTap`
- **Local folder:** `C:\Users\hp\Documents\tableTap`
- **Mode:** free-tier demo and portfolio project (Rs 0)
- **Payment gateway:** Cashfree sandbox. It replaced Razorpay on 2026-12-06, because Razorpay's signup asked for a PAN the owner did not want to provide

---

## Done

### Environment and accounts
- [x] Windows 10 setup: Python 3.14.7, Node 24.21.0, Git 2.56.0
- [x] Project folder `C:\Users\hp\Documents\tableTap` (renamed from `dineqr`)
- [x] Git repository created and connected to GitHub
- [x] Backend virtual environment in `backend\.venv`
- [x] Backend packages: fastapi, uvicorn, sqlalchemy, psycopg[binary], python-dotenv, pytest, httpx, pwdlib[argon2], pyjwt
- [x] `backend/requirements.txt` regenerated with `pip freeze` after the security packages were added
- [x] `.gitignore` excludes `.venv`, `.env`, `__pycache__`, `node_modules`
- [x] Neon PostgreSQL project created, connection string in `backend/.env`
- [x] Render, Vercel, Cloudinary accounts (from an earlier project, reused)
- [x] GitHub account
- [x] Cashfree sandbox account. Payment Gateway test App ID and Secret Key saved in `backend\.env` (values never shared in chat)
- [x] `JWT_SECRET` saved in `backend\.env` (random value, never shared in chat)
- [x] Razorpay: abandoned, do not use

### Module 1: Database (complete, committed as `be64da8`)
- [x] `app/db/database.py`: engine with `pool_pre_ping`, shared `Base`
- [x] Eight SQLAlchemy models in `app/models/`: restaurant, restaurant_table, menu_item, table_session, order, order_item, service_request, payment
- [x] Integrity rules in the database: CHECK constraints on status values, positive quantities and amounts, unique table labels and QR tokens, unique gateway payment ID
- [x] `app/db/init_db.py` creates all tables in Neon
- [x] Verified: all 8 tables visible in the Neon console

### Module 2: Menu API (complete, committed as `42e7631`)
- [x] `app/db/database.py`: `SessionLocal` and `get_db()` dependency
- [x] `app/main.py`: FastAPI app, `/health`, menu router under `/api`
- [x] `GET /api/menu/{restaurant_id}`: available dishes, sorted by category and name, prices in paise
- [x] Verified: 4 available dishes returned, sold-out dish hidden

### Module 3: Ordering and billing (complete)
- [x] `app/services/billing.py`: `calculate_line_total` and `calculate_bill_total`, integer paise, input validation
- [x] `app/services/orders.py`: `place_order` reads prices from the database, locks the session row with `with_for_update()`, sets the add-on flag, snapshots prices into `order_items`, rejects orders while an online payment is pending, rolls back on any failure
- [x] `app/services/bill.py`: `get_session_bill` recalculates the running total from stored line items
- [x] `app/schemas/order.py`: `OrderCreate` (no price field, quantity limits, minimum one item)
- [x] `app/api/routes/orders.py`:
  - `POST /api/sessions/{session_id}/orders` returns 201; business-rule errors return 400
  - `GET /api/sessions/{session_id}/bill` returns lines and total; unknown session returns 404
- [x] `app/main.py`: orders router registered
- [x] Verified in `/docs`: first order `is_add_on: false`, second `is_add_on: true`, sold-out item returns 400 and names the item, running bill for session 1 totals `60000` paise (Rs 600)
- [x] Verified in Neon: `order_items` stores the price snapshot
- [x] `pytest.ini`: sets the test import path to `backend`
- [x] `tests/test_billing.py`: 5 unit tests pass
- [x] `tests/test_concurrency.py`: two simultaneous first orders yield exactly one first order and one add-on. Confirms the row lock works
- [ ] Optional: remove `.with_for_update()` and confirm the concurrency test fails (proves the test catches races)

### Module 4: Live kitchen channel (backend complete, committed)
- [x] `app/realtime/manager.py`: `KitchenConnectionManager` tracks open kitchen screens per restaurant, broadcasts messages, removes dead connections. One shared instance named `manager`
- [x] `app/api/routes/kitchen.py`:
  - `WebSocket /api/kitchen/{restaurant_id}/ws`: kitchen screen connection, removed on disconnect
  - `GET /api/kitchen/{restaurant_id}/orders?after=N`: catch-up call, returns orders with id greater than N and their items
  - `PATCH /api/kitchen/orders/{order_id}/status`: moves an order to its next status and broadcasts the change
- [x] `app/services/kitchen.py`: `ALLOWED_TRANSITIONS` (pending to preparing to served, no backward moves), `get_orders_since` (one batched item query), `update_order_status` (row lock, transition check, rollback on failure)
- [x] `app/schemas/order.py`: `OrderStatusUpdate` restricts status to `pending`, `preparing`, `served`
- [x] `app/api/routes/orders.py`: order creation is async, runs database work in a thread pool, and broadcasts `new_order` after commit
- [x] Verified: live `new_order` event, catch-up call, status change event, invalid move rejected with 400
- [ ] Browser reconnect loop (client side). Deferred to Module 9

### Module 5: Payments with Cashfree sandbox (complete except two checks)
- [x] `app/core/config.py`: `get_required(name)` reads settings and fails with a clear message
- [x] `app/services/webhook_signature.py`: `compute_signature`, `verify_signature` (constant-time comparison), `is_fresh` (5-minute replay window)
- [x] `tests/test_webhook_signature.py`: 7 tests pass
- [x] `app/services/cashfree.py`: `create_cashfree_order` calls `POST https://sandbox.cashfree.com/pg/orders` with the Payment Gateway keys, amount converted to rupees only at this boundary, 10-second timeout
- [x] `app/services/payments.py`: `start_online_payment` locks the session, calculates the total on the server, records a pending payment, calls the gateway outside the lock, marks the payment `failed` if the gateway call fails, rejects a second pending payment for the same session
- [x] `app/api/routes/payments.py`: `POST /api/sessions/{session_id}/payments/online`, phone number validated by pattern, returns 201 with `payment_session_id`
- [x] Verified live in the Cashfree sandbox: order created (201, amount 72000 paise); the 401 from wrong keys was recorded as `failed`; a repeat request while pending returned 400
- [x] `app/services/payment_webhook.py`: `apply_cashfree_event` matches on `order.order_id`, rejects amount mismatches, is idempotent through final statuses, closes the session only on `SUCCESS`, frees the table on `FAILED` or `USER_DROPPED`
- [x] `app/api/routes/webhooks.py`: `POST /api/webhooks/cashfree` reads the raw body, verifies the signature with the client secret, checks freshness, then parses and applies the event
- [x] `scripts/send_test_webhook.py`: signed local test that signs the exact body bytes
- [x] Verified: signed `SUCCESS` webhook returned `completed`; payment 2 is `completed`; session 1 is `closed` with a timestamp
- [x] Verified: duplicate delivery returns `ignored: already final`; forged signature returns `401 Invalid signature.`
- [x] Fixed: `NoReferencedTableError` in the webhook path. `app/models/__init__.py` now imports every model centrally
- [ ] Confirm the real signing key with Cashfree. The local test signs with the client secret, which matches Cashfree's payment docs, but no real Cashfree webhook has arrived yet. Needs a public address (ngrok or deployment)
- [ ] Pending payments that never get a webhook stay `pending` and block the bill. Add an expiry or staff cancel path (owner dashboard, Module 10)

### Module 6: Security (complete except owner route protection, which comes with Module 10)
- [x] `app/core/security.py`: Argon2 password hashing (`pwdlib`), admin, kitchen, and table JWT tokens (`pyjwt`). Each token has a `role` claim, so one role can't open another's routes
- [x] `app/api/routes/auth.py`:
  - `POST /api/auth/admin/login`: owner email and password, returns an admin token (8 hours). Same error for unknown email and wrong password
  - `POST /api/auth/kitchen/login`: restaurant ID and shared kitchen password, returns a kitchen token (12 hours)
- [x] Restaurant 1 has an owner password hash and a kitchen password hash in Neon (the `kitchen_password_hash` column was added with a manual `ALTER TABLE`)
- [x] `app/models/restaurant.py`: `kitchen_password_hash` column added to the model
- [x] `app/core/kitchen_auth.py`: `HTTPBearer` scheme (the Authorize button appears in `/docs`), `require_kitchen_header` for HTTP routes, `check_kitchen_token` for the WebSocket
- [x] `app/api/routes/kitchen.py`:
  - The WebSocket requires `?token=`. Invalid tokens are accepted, then closed with code 1008
  - `GET /api/kitchen/{restaurant_id}/orders` requires a kitchen token for the same restaurant
  - `PATCH /api/kitchen/orders/{order_id}/status` requires a kitchen token and checks the order belongs to that restaurant before changing anything (403 otherwise)
- [x] Table PIN hashed (`pin_hash`, Argon2). Plain PIN is no longer stored
- [x] Table PIN gate: `POST /api/tables/unlock` (`app/services/table_pin.py`, `app/api/routes/tables.py`)
  - Correct PIN returns a table token (`role: "table"`, 3 hours)
  - Five wrong PINs lock the table for 15 minutes; the correct PIN is refused during the lock (429 with `Retry-After`)
  - Counter and lock stored on the table row, checked under a row lock
- [x] Verified: admin and kitchen login return tokens; status change returns 401 without a token and 200 with one; authenticated WebSocket receives `status_changed`; unauthenticated WebSocket closes with 1008
- [x] Verified: 20 tests pass (`pytest -v`), including the Neon concurrency test
- [x] Admin login lockout (2026-12-12): `app/services/admin_login.py`. Five wrong passwords lock the owner account for 15 minutes. During a lock, the right password is refused too. Every failure returns the same 401 message, so the response doesn't reveal which emails have accounts or whether an account is locked
- [x] Verified: 25 tests pass (`pytest -v`), including the Neon concurrency test and five new admin login tests
- [ ] Check the owner routes are protected by an admin token before the owner dashboard is built (Module 10). `app/core/auth_deps.py` is unused until then

### Module 7: Customer app (backend complete; PIN screen and menu page built, cart in Module 8)
- [x] `app/services/table_session.py`: `get_or_open_session` opens the table's bill on the first correct PIN, or joins the open one. The table row is locked, so two unlocks at once can't open two bills. A table waiting for cash payment refuses new unlocks (409)
- [x] `app/core/table_auth.py`: `require_table_session` checks the table token belongs to the table that owns the session (401 without a valid token, 404 for an unknown session, 403 for another table's token)
- [x] `POST /api/tables/unlock` returns `session_id` along with the table token
- [x] Order and bill routes (`/api/sessions/{id}/orders`, `/api/sessions/{id}/bill`) and the online payment route require the table token
- [x] `GET /api/tables/me` (table token): returns the table number, restaurant id, and the open session id
- [x] `app/core/table_auth.py`: `require_table_token` (token only) and `require_table_session` (token plus the session's own table)
- [x] CORS enabled for `http://localhost:5173`. Add the Vercel address in Module 11
- [x] Verified: 30 tests passed before `/me` was added. With `/me`, expect 31; confirm with `pytest -v`
- [x] Frontend set up in `frontend\`: React with Vite, Tailwind v4, `.env` with `VITE_API_URL`
- [x] Design direction chosen: warm paper background, ink text, chili red accent, herb green for Veg, saffron for Bestseller. Fraunces for headings, Manrope for body text (`src/index.css`)
- [x] Four images generated with Gemini and saved in `frontend\public\images\` (paper texture, menu header, welcome, empty plate)
- [x] PIN screen at `/t/:qrToken` (`src/pages/PinGate.jsx`): unlocks the table and stores the table token in sessionStorage (this tab only)
- [x] Menu page at `/menu` (`src/pages/Menu.jsx`): category tabs, Veg / Non-veg filter, Bestseller badge, English / Local toggle, prices in rupees from paise
- [x] Verified: PIN `1234` unlocked table T1 in the browser, and the menu route loaded
- [ ] Verify the menu page in the browser: categories, filters, badges, and the toggle
- [ ] Local language: one local name per dish for now. Telugu and Hindi need separate fields later (decide before the owner dashboard)
- [ ] Cart, add-to-order, order tracker, service buttons (Module 8)

## In progress

Module 7: verify the menu page in the browser, then Module 8 (cart and checkout).

## Remaining

| Module | Phase | Work |
|---|---|---|
| 5 (checks) | 2 | Real Cashfree webhook once a public address exists (ngrok or deployment) |
| 6 (remaining) | 2 | Owner route protection (Module 10) |
| 7 (frontend) | 3 | Customer app: PIN screen and menu done; verify in browser. Cart and tracker in Module 8 |
| 8 | 3 | Cart, order tracker, service buttons, checkout (Cashfree checkout in the browser) |
| 9 | 4 | Kitchen display with sound alerts, status buttons, browser reconnect loop calling the catch-up endpoint |
| 10 | 4 | Owner dashboard: floor map, QR generator, menu manager, analytics, staff cancel for stuck payments |
| 11 | 5 | Deploy backend (Render), frontend (Vercel), UptimeRobot keep-alive |
| 12 | 5 | End-to-end test: real order, sandbox payment, cash close |

## Accounts still to create
- [ ] UptimeRobot (Module 11)

## Open items
- [ ] Seed script before deployment, so the sample menu isn't lost when the database is recreated
- [ ] Test table PIN is `1234` (restaurant 1, table T1). Change it or clear the test data before deployment
- [ ] Module 11 fixes, agreed: (1) lock the kitchen login after five wrong passwords, like the admin login; (2) when Cashfree times out, leave the payment pending instead of marking it failed
- [ ] Module 11: add the Vercel address to CORS, and move the table PIN and test data out of the demo
- [ ] Minor, after Module 11: timing leak on admin and kitchen login for unknown emails; delete the unused `auth_deps.py`; move the duplicated `_as_utc` helper to one place
- [ ] Clear development test data in Neon before deployment: restaurant 1, table T1 (token `test-token-t1`), the test sessions, orders, and payments
- [ ] Test data: session 1 is `closed`. Start a new session before testing orders again
- [ ] Shared `tests/conftest.py` that imports every model once for the test suite
- [ ] Alembic for schema changes. The `kitchen_password_hash` column was added with a manual `ALTER TABLE`, and `create_all` won't add columns to existing tables. Set up Alembic before deployment
- [ ] Refinement: the status route and payment route pick 404 or 400 by matching the error text. Replace with separate exception classes when the services grow
- [x] Refinement: the payment route returns a raw 500 when Cashfree rejects the call (now a clear 502)
- [ ] Known limit: the WebSocket manager keeps connections in memory, so it works on one server process only
- [ ] Known limit: the WebSocket token sits in the URL, so it can appear in server logs. Keep kitchen tokens short-lived (12 hours) and never log URLs in production
- [x] Confirmed the Module 3 to Module 6 commits are on GitHub `main`
- [ ] Session close for cash payments: staff marks the bill paid and closes the table (owner dashboard, Module 10). Online payments close the session through the webhook

## Notes from this session
- Files created with `code <path>` from the wrong folder land in the root `app\`. Run `code` from inside `backend` for backend files.
- Pylance warnings about unresolved `app.` imports mean the editor's workspace root is wrong, or the file is missing. Confirm with `Get-ChildItem`, then open `backend` as the folder.
- PowerShell differs from Command Prompt. `type nul > file` fails in PowerShell. Use `New-Item -ItemType File`.
- `NoReferencedTableError` means a table's foreign key points to a model that was never imported. The fix is the central import in `app/models/__init__.py`. Any new model must be added there.
- `create_all` creates missing tables but never adds columns to existing ones. Column additions need a manual `ALTER TABLE` until Alembic is in place.
- In `/docs`, the Authorize button appears only for routes that use `HTTPBearer`. Paste the token alone into Authorize, without the word `Bearer`. In a raw header, the word `Bearer` and one space come first.
- A WebSocket accepts the connection before it closes with 1008, so the browser briefly fires `onopen`. A close with code 1008 means the token was rejected.
- Never paste secrets or tokens into chat. Check `.env` with a length check or an import test.
- Cashfree's docs contain both "webhook secret" and "client secret" wording. The payment docs sign with the client secret, which is what the code uses.
- Money conversion happens only at the gateway boundary. Cashfree uses rupees as decimals. Everything in the database is paise.
- Amounts in the webhook are compared in paise. A mismatch leaves the payment `pending` for review and never completes it.
- Local webhook test, from `backend`: `python -m scripts.send_test_webhook <gateway_order_id> <amount_in_rupees> SUCCESS`. The amount is in rupees.
- Run the server with `uvicorn app.main:app --reload` from `backend`. Restart after changing `main.py`, a route file, or a model.

## How to resume next session
1. Open PowerShell and go to the backend:
   ```
   cd C:\Users\hp\Documents\tableTap\backend
   .\.venv\Scripts\Activate.ps1
   ```
2. Run the tests:
   ```
   pytest -v
   ```
3. Start the server:
   ```
   uvicorn app.main:app --reload
   ```
   Then open `http://127.0.0.1:8000/docs`.
4. Verify the menu page in the browser, then start Module 8 (cart and checkout).

## Session log
- **2026-12-05 (session 1):** Environment set up, accounts verified, repository created and pushed. Modules 1 and 2 completed. Module 3 started with the billing calculation.
- **2026-12-06 (session 2):** Module 3 completed, including the running bill and concurrency test. Module 4 backend completed: WebSocket kitchen channel, status updates, catch-up sync. Module 5 started: Razorpay blocked by the PAN requirement, switched to Cashfree sandbox. Webhook signature logic tested. Online payment created in the Cashfree sandbox.
- **2026-12-07 (session 2, continued):** Guards added so orders and a second payment are blocked while a payment is pending. Payment route and live sandbox order confirmed. Gateway keys fixed after a 401. Webhook route written.
- **2026-12-08 (session 3):** Webhook verified end to end. A signed `SUCCESS` event completed the payment and closed the session. Fixed the foreign-key import error with a central model import. Module 5 duplicate and forged-signature checks passed. Module 6 started: admin and kitchen login with Argon2 and JWT, kitchen token checks on the WebSocket and status routes, ownership check before status changes. Authenticated WebSocket verified live.
- **2026-12-12 (session 4):** Review fixes. Table PIN now stored as a hash (`pin_hash`, Argon2) instead of plain text. Cashfree failures return 502 instead of 500, without gateway text. `requirements.txt` re-saved as UTF-8 for Render. Fixes merged to `main` through pull request #1.
- **2026-12-12 (session 4, continued):** Table PIN gate built and tested: five wrong PINs lock a table for 15 minutes, and a correct PIN returns a 3-hour table token. 20 tests pass, including the Neon concurrency test.
- **2026-12-12 (session 4, evening):** Admin login lockout built and tested: five wrong passwords lock the owner account for 15 minutes. 25 tests pass.
- **2026-12-12 (session 4, late evening):** Module 7 backend built and tested: unlock opens or joins the table's bill, and ordering and payment routes require the table token. 30 tests pass.

**Neon SQL already run** (for reference):
```sql
ALTER TABLE restaurant_tables RENAME COLUMN pin TO pin_hash;
ALTER TABLE restaurant_tables ALTER COLUMN pin_hash TYPE VARCHAR(255);
ALTER TABLE restaurant_tables ADD COLUMN failed_pin_attempts INTEGER NOT NULL DEFAULT 0;
ALTER TABLE restaurant_tables ADD COLUMN locked_until TIMESTAMPTZ;
ALTER TABLE restaurants ADD COLUMN failed_login_attempts INTEGER NOT NULL DEFAULT 0;
ALTER TABLE restaurants ADD COLUMN login_locked_until TIMESTAMPTZ;
```
- **2026-12-12 (session 4, end of day):** Table info endpoint (`/api/tables/me`) added. Frontend set up with React, Vite, and Tailwind. Warm paper design direction and four Gemini images in place. PIN screen works end to end (table T1, PIN 1234). Menu page built with categories, Veg / Non-veg filter, Bestseller badge, and English / Local toggle. Local language kept to one name for now. Module 11 fixes agreed.
