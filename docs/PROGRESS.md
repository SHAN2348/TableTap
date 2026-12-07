# TableTap: Progress Log

Last updated: 2026-12-06, late evening (end of session 2)

---

## Project at a glance

- **Name:** TableTap (formerly DineQR)
- **Purpose:** QR-based self-ordering and table payments for small restaurants
- **Repository:** `https://github.com/SHAN2348/TableTap`
- **Local folder:** `C:\Users\hp\Documents\tableTap`
- **Mode:** free-tier demo and portfolio project (Rs 0)

---

## Done

### Environment and accounts
- [x] Windows 10 setup: Python 3.14.7, Node 24.21.0, Git 2.56.0
- [x] Project folder `C:\Users\hp\Documents\tableTap` (renamed from `dineqr`)
- [x] Git repository created and connected to GitHub
- [x] Backend virtual environment in `backend\.venv`
- [x] Backend packages: fastapi, uvicorn, sqlalchemy, psycopg[binary], python-dotenv, pytest
- [x] `backend/requirements.txt` generated with `pip freeze`
- [x] `.gitignore` excludes `.venv`, `.env`, `__pycache__`, `node_modules`
- [x] Neon PostgreSQL project created, connection string in `backend/.env`
- [x] Render, Vercel, Cloudinary accounts (from an earlier project, reused)
- [x] GitHub account

### Module 1: Database (complete, committed as `be64da8`)
- [x] `app/db/database.py`: engine with `pool_pre_ping`, shared `Base`
- [x] Eight SQLAlchemy models in `app/models/`: restaurant, restaurant_table, menu_item, table_session, order, order_item, service_request, payment
- [x] Integrity rules in the database: CHECK constraints on status values, positive quantities and amounts, unique table labels and QR tokens, unique Razorpay payment ID
- [x] `app/db/init_db.py` creates all tables in Neon
- [x] Verified: all 8 tables visible in the Neon console

### Module 2: Menu API (complete, committed as `42e7631`)
- [x] `app/db/database.py`: `SessionLocal` and `get_db()` dependency
- [x] `app/main.py`: FastAPI app, `/health`, menu router under `/api`
- [x] `GET /api/menu/{restaurant_id}`: available dishes, sorted by category and name, prices in paise
- [x] Verified: 4 available dishes returned, sold-out dish hidden

### Module 3: Ordering and billing (complete)
- [x] `app/services/billing.py`: `calculate_line_total` and `calculate_bill_total`, integer paise, input validation
- [x] `app/services/orders.py`: `place_order` reads prices from the database, locks the session row with `with_for_update()`, sets the add-on flag, snapshots prices into `order_items`, rolls back on any failure
- [x] `app/services/bill.py`: `get_session_bill` recalculates the running total from stored line items
- [x] `app/schemas/order.py`: `OrderCreate` (no price field, quantity limits, minimum one item)
- [x] `app/api/routes/orders.py`:
  - `POST /api/sessions/{session_id}/orders` returns 201; business-rule errors return 400
  - `GET /api/sessions/{session_id}/bill` returns lines and total; unknown session returns 404
- [x] `app/main.py`: orders router registered
- [x] Verified in `/docs`:
  - First order returns `is_add_on: false`
  - Second order returns `is_add_on: true`
  - Sold-out item returns 400 and names the item
  - Running bill for session 1: 4 lines, `total_paise: 60000` (₹600)
- [x] Verified in Neon: `order_items` stores the price snapshot (Masala Dosa 6000, Chicken Biryani 18000)
- [x] `pytest.ini`: sets the test import path to `backend`
- [x] `tests/test_billing.py`: 5 unit tests pass
- [x] `tests/test_concurrency.py`: two simultaneous first orders yield exactly one first order and one add-on. Passes, which confirms the row lock works
- [ ] Optional: remove `.with_for_update()` and confirm the concurrency test fails (proves the test catches races)

### Module 4: Live kitchen channel (backend complete)
- [x] `app/realtime/manager.py`: `KitchenConnectionManager` tracks open kitchen screens per restaurant, broadcasts messages, removes dead connections. One shared instance named `manager`
- [x] `app/api/routes/kitchen.py`:
  - `WebSocket /api/kitchen/{restaurant_id}/ws`: kitchen screen connection, removed on disconnect
  - `GET /api/kitchen/{restaurant_id}/orders?after=N`: catch-up call, returns orders with id greater than N and their items
  - `PATCH /api/kitchen/orders/{order_id}/status`: moves an order to its next status and broadcasts the change
- [x] `app/services/kitchen.py`:
  - `ALLOWED_TRANSITIONS`: pending → preparing → served, no backward moves
  - `get_orders_since`: one batched query for items
  - `update_order_status`: row lock on the order, transition check, rollback on failure
- [x] `app/schemas/order.py`: `OrderStatusUpdate` restricts status to `pending`, `preparing`, `served`
- [x] `app/api/routes/orders.py`: order creation is async, runs the database work in a thread pool, and broadcasts `new_order` after commit
- [x] `app/main.py`: kitchen router registered
- [x] Verified:
  - Kitchen screen receives `new_order` live, without refresh
  - Catch-up call returns all orders with items
  - Status change returns 200 and the screen receives `status_changed`
  - Invalid move (preparing → pending) returns 400 and is rejected
- [ ] Browser reconnect loop (client side). Deferred to Module 9, when the kitchen screen is built
- [ ] Kitchen connection has no authentication yet. Added in Module 6

## In progress

Nothing in progress.

## Remaining

| Module | Phase | Work |
|---|---|---|
| 5 | 2 | Razorpay order creation and idempotent webhook verification |
| 6 | 2 | Table PIN gate with rate limiting and session token; admin login (hashed passwords, JWT); authentication for kitchen socket and status endpoints |
| 7 | 3 | Customer app: QR menu, PIN gate, bilingual switcher |
| 8 | 3 | Cart, order tracker, service buttons, checkout |
| 9 | 4 | Kitchen display with sound alerts, status flow buttons, and the browser reconnect loop that calls the catch-up endpoint |
| 10 | 4 | Owner dashboard: floor map, QR generator, menu manager, analytics |
| 11 | 5 | Deploy backend (Render), frontend (Vercel), UptimeRobot keep-alive |
| 12 | 5 | End-to-end test: real order, Razorpay test payment |

## Accounts still to create
- [ ] UptimeRobot (Module 11)
- [ ] Razorpay test mode (Module 5)

## Open items
- [ ] Add a seed script before deployment, so the sample menu isn't lost when the database is recreated
- [ ] Clear development test data in Neon before deployment: restaurant 1, table T1 (token `test-token-t1`), the test sessions and orders
- [ ] Add a shared `tests/conftest.py` that imports every model once, so new tests don't hit missing foreign-key tables
- [ ] Refinement: the status route picks 404 or 400 by matching the error text. Replace with separate exception classes when the services grow
- [ ] Known limit: the WebSocket manager keeps connections in memory, so it works on one server process only. A multi-process deployment would need a shared channel such as Redis
- [ ] Security: the kitchen socket and status endpoints have no authentication yet (Module 6)
- [ ] Commit Module 4 and push, if not yet done
- [ ] Block new orders and a second online payment while an online payment is pending for the session (fix in Module 5, before the payment route)

## Notes from this session
- Files created with `code <path>` from the wrong folder land in the root `app\`. Run `code` from inside `backend` for backend files.
- Pylance warnings about unresolved `app.` imports mean the editor's workspace root is wrong. Open `backend` as the folder, or confirm the file location.
- PowerShell differs from Command Prompt. `type nul > file` fails in PowerShell. Use `New-Item -ItemType File`.
- A test that touches a foreign key must import every model that the foreign key points to, or SQLAlchemy raises `NoReferencedTableError`.
- Two terminals are enough: one for the server, one for commands and git.
- Browser console tests: connect a WebSocket to `ws://127.0.0.1:8000/api/kitchen/1/ws` and log `onmessage` to see live events.
- Run the server with `uvicorn app.main:app --reload` from `backend`. Restart it after changing `main.py` or any route file.
- Async routes (`async def`) wrap blocking database work in `run_in_threadpool`, so the WebSocket connections stay responsive.

## How to resume next session
1. Open PowerShell and go to the backend:
   ```
   cd C:\Users\hp\Documents\tableTap\backend
   .\.venv\Scripts\Activate.ps1
   ```
2. Start the server:
   ```
   uvicorn app.main:app --reload
   ```
   Then open `http://127.0.0.1:8000/docs`.
3. Run the tests:
   ```
   pytest -v
   ```
4. Start Module 5: Razorpay order creation and webhook verification. Add the Razorpay test keys to `backend\.env` first, and never paste them into chat.

## Session log
- **2026-12-05 (session 1):** Environment set up, accounts verified, repository created and pushed. Modules 1 and 2 completed. Module 3 started with the billing calculation.
- **2026-12-06 (session 2):** Module 3 completed: order placement with row locking, add-on logic, sold-out handling, price snapshots, running bill endpoint, and unit and concurrency tests. Module 4 backend completed: WebSocket kitchen channel, live new-order broadcast, status updates with transition rules, and catch-up sync endpoint. Fixed Windows path problems, the pytest import path, Pylance workspace warnings, and a missing model import in the concurrency test.


