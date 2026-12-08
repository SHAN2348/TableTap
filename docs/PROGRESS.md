# TableTap: Progress Log

Last updated: 2026-12-08 (session 3)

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
- [x] Backend packages: fastapi, uvicorn, sqlalchemy, psycopg[binary], python-dotenv, pytest, httpx
- [x] `backend/requirements.txt` regenerated with `pip freeze` after adding httpx
- [x] `.gitignore` excludes `.venv`, `.env`, `__pycache__`, `node_modules`
- [x] Neon PostgreSQL project created, connection string in `backend/.env`
- [x] Render, Vercel, Cloudinary accounts (from an earlier project, reused)
- [x] GitHub account
- [x] Cashfree sandbox account. Payment Gateway test App ID and Secret Key saved in `backend\.env` (values never shared in chat)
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
- [ ] Kitchen connection has no authentication yet. Added in Module 6

### Module 5: Payments with Cashfree sandbox (complete except two checks)
- [x] `app/core/config.py`: `get_required(name)` reads settings and fails with a clear message
- [x] `app/services/webhook_signature.py`: `compute_signature`, `verify_signature` (constant-time comparison), `is_fresh` (5-minute replay window)
- [x] `tests/test_webhook_signature.py`: 7 tests pass
- [x] `app/services/cashfree.py`: `create_cashfree_order` calls `POST https://sandbox.cashfree.com/pg/orders` with the Payment Gateway keys, amount converted to rupees only at this boundary, 10-second timeout
- [x] `app/services/payments.py`: `start_online_payment` locks the session, calculates the total on the server, records a pending payment, calls the gateway outside the lock, marks the payment `failed` if the gateway call fails, and rejects a second pending payment for the same session
- [x] `app/api/routes/payments.py`: `POST /api/sessions/{session_id}/payments/online`, phone number validated by pattern, returns 201 with `payment_session_id`
- [x] Verified live in the Cashfree sandbox: order created (201, amount 72000 paise); the 401 from wrong keys was recorded as `failed`; a repeat request while pending returned 400
- [x] `app/services/payment_webhook.py`: `apply_cashfree_event` matches on `order.order_id`, rejects amount mismatches, is idempotent through final statuses, closes the session only on `SUCCESS`, and frees the table on `FAILED` or `USER_DROPPED`
- [x] `app/api/routes/webhooks.py`: `POST /api/webhooks/cashfree` reads the raw body, verifies the signature with the client secret, checks freshness, then parses and applies the event
- [x] `scripts/send_test_webhook.py`: signed local test, signs the exact body bytes
- [x] Verified: signed `SUCCESS` webhook returned `completed`; payment 2 is `completed`; session 1 is `closed` with a timestamp
- [x] Fixed: `NoReferencedTableError` in the webhook path. `app/models/__init__.py` now imports every model, so no module can miss a foreign-key table
- [ ] Duplicate-delivery check: run the same webhook command again. Expected `"outcome": "ignored: already final"`
- [ ] Forged-signature check: a request with a wrong signature should return `401 Invalid signature.` (covered by unit tests; confirm through the route once)
- [ ] Confirm the real signing key with Cashfree. The local test signs with the client secret, and that matches Cashfree's payment docs, but no real Cashfree webhook has arrived yet. This needs a public address (ngrok or deployment)
- [ ] Pending payments that never get a webhook stay `pending` and block the bill. Add an expiry or staff cancel path (Module 8 or the owner dashboard)

## In progress

Nothing in progress.

## Remaining

| Module | Phase | Work |
|---|---|---|
| 5 (checks) | 2 | Duplicate-delivery and forged-signature checks; real Cashfree webhook once a public address exists |
| 6 | 2 | Table PIN gate with rate limiting and session token; admin login (hashed passwords, JWT); authentication for kitchen socket and status endpoints |
| 7 | 3 | Customer app: QR menu, PIN gate, bilingual switcher |
| 8 | 3 | Cart, order tracker, service buttons, checkout (Cashfree checkout in the browser) |
| 9 | 4 | Kitchen display with sound alerts, status buttons, browser reconnect loop calling the catch-up endpoint |
| 10 | 4 | Owner dashboard: floor map, QR generator, menu manager, analytics, staff cancel for stuck payments |
| 11 | 5 | Deploy backend (Render), frontend (Vercel), UptimeRobot keep-alive |
| 12 | 5 | End-to-end test: real order, sandbox payment, cash close |

## Accounts still to create
- [ ] UptimeRobot (Module 11)

## Open items
- [ ] Add a seed script before deployment, so the sample menu isn't lost when the database is recreated
- [ ] Clear development test data in Neon before deployment: restaurant 1, table T1 (token `test-token-t1`), the test sessions, orders, and payments
- [ ] Test data: session 1 is now `closed`. Start a new session (new table or new session row) before testing orders again
- [ ] Add a shared `tests/conftest.py` that imports every model once for the test suite
- [ ] Refinement: the status route and payment route pick 404 or 400 by matching the error text. Replace with separate exception classes when the services grow
- [ ] Refinement: the payment route returns a raw 500 when Cashfree rejects the call (for example, 401). Catch `httpx.HTTPStatusError` and return a clear `502` with a message
- [ ] Known limit: the WebSocket manager keeps connections in memory, so it works on one server process only
- [ ] Security: the kitchen socket and status endpoints have no authentication yet (Module 6)
- [ ] Confirm the Module 3 to Module 5 commits are pushed: run `git log --oneline` and `git status`

## Notes from this session
- Files created with `code <path>` from the wrong folder land in the root `app\`. Run `code` from inside `backend` for backend files.
- Pylance warnings about unresolved `app.` imports mean the editor's workspace root is wrong, or the file is missing. Confirm the file exists with `Get-ChildItem`, then open `backend` as the folder.
- PowerShell differs from Command Prompt. `type nul > file` fails in PowerShell. Use `New-Item -ItemType File`.
- `NoReferencedTableError` means a table's foreign key points to a model that was never imported. The fix is the central import in `app/models/__init__.py`. Any new model must be added there.
- Never paste secrets into chat. Check `.env` with a length check or an import test, which shows only the length or True or False.
- Cashfree's docs contain both "webhook secret" and "client secret" wording. The payment docs sign with the client secret, which is what the code uses.
- Money conversion happens only at the gateway boundary. Cashfree sends and receives rupees as decimals. Everything in the database is paise.
- Amounts in the webhook are compared in paise. A mismatch leaves the payment `pending` for review and never completes it.
- Run the server with `uvicorn app.main:app --reload` from `backend`. Restart it after changing `main.py`, a route file, or a model.
- Local test commands run from `backend`: `python -m scripts.send_test_webhook <gateway_order_id> <amount_in_rupees> SUCCESS`. The amount is in rupees, not paise.
- Async routes wrap blocking database work in `run_in_threadpool`, so WebSocket connections stay responsive.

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
4. Finish the two Module 5 checks: the duplicate webhook, and the forged signature.
5. Start Module 6: the table PIN gate first, in `app\services\pin.py`.

## Session log
- **2026-12-05 (session 1):** Environment set up, accounts verified, repository created and pushed. Modules 1 and 2 completed. Module 3 started with the billing calculation.
- **2026-12-06 (session 2):** Module 3 completed, including the running bill and concurrency test. Module 4 backend completed: WebSocket kitchen channel, status updates, catch-up sync. Module 5 started: Razorpay blocked by the PAN requirement, switched to Cashfree sandbox. Webhook signature logic tested. Online payment created in the Cashfree sandbox.
- **2026-12-07 (session 2, continued):** Guards added so orders and a second payment are blocked while a payment is pending. Payment route and live sandbox order confirmed. Gateway keys fixed after a 401. Webhook route written.
- **2026-12-08 (session 3):** Webhook verified end to end. A signed `SUCCESS` event completed the payment and closed the session. Fixed the foreign-key import error by loading every model centrally. Module 5 is complete except for the two checks above.
