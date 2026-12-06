# TableTap: Progress Log

Last updated: 2026-12-06, evening (end of session 2)

---

## Done

### Environment and accounts
- [x] Windows 10 setup: Python 3.14.7, Node 24.21.0, Git 2.56.0
- [x] Project folder `C:\Users\hp\Documents\tableTap` (renamed from `dineqr`)
- [x] Git repository: `https://github.com/SHAN2348/TableTap`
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
- [x] `app/schemas/order.py`: request shape with no price field, quantity limits, minimum one item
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
- [x] `tests/test_billing.py`: 5 unit tests pass
- [x] `tests/test_concurrency.py`: two simultaneous first orders yield exactly one first order and one add-on. Passes, which confirms the row lock works
- [x] `pytest.ini` added so tests can import `app`
- [ ] Optional: remove `.with_for_update()` and confirm the concurrency test fails (proves the test catches races)

## In progress

Nothing in progress.

## Remaining

| Module | Phase | Work |
|---|---|---|
| 4 | 2 | WebSocket kitchen channel with reconnect and missed-order sync |
| 5 | 2 | Razorpay order creation and idempotent webhook verification |
| 6 | 2 | Table PIN gate with rate limiting and session token; admin login (hashed passwords, JWT) |
| 7 | 3 | Customer app: QR menu, PIN gate, bilingual switcher |
| 8 | 3 | Cart, order tracker, service buttons, checkout |
| 9 | 4 | Kitchen display with sound alerts and status flow |
| 10 | 4 | Owner dashboard: floor map, QR generator, menu manager, analytics |
| 11 | 5 | Deploy backend (Render), frontend (Vercel), UptimeRobot keep-alive |
| 12 | 5 | End-to-end test: real order, Razorpay test payment |

## Accounts still to create
- [ ] UptimeRobot (Module 11)
- [ ] Razorpay test mode (Module 5)

## Open items
- [ ] Add a seed script before deployment, so the sample menu isn't lost when the database is recreated
- [ ] Clear development test data in Neon before deployment: restaurant 1, table T1 (token `test-token-t1`), and the test sessions and orders
- [ ] Add a shared `tests/conftest.py` that imports every model once, so new tests don't hit missing foreign-key tables

## Notes from this session
- Files created with `code <path>` from the wrong folder land in the root `app\`. Run `code` from inside `backend` for backend files.
- Pylance warnings about unresolved `app.` imports mean the editor's workspace root is wrong. Open `backend` as the folder, or confirm the file location.
- PowerShell differs from Command Prompt. `type nul > file` fails in PowerShell. Use `New-Item -ItemType File`.
- A test that touches a foreign key must import every model that the foreign key points to, or SQLAlchemy raises `NoReferencedTableError`.
- Two terminals are enough: one for the server, one for commands and git.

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
4. Start Module 4: the WebSocket kitchen channel in `app\realtime\`.

## Session log
- **2026-12-05 (session 1):** Environment set up, accounts verified, repository created and pushed. Modules 1 and 2 completed. Module 3 started with the billing calculation.
- **2026-12-06 (session 2):** Module 3 completed: order placement service with row locking, order schema and endpoint, add-on logic, sold-out handling, price snapshots, running bill endpoint, and unit and concurrency tests. Fixed Windows path problems, the pytest import path, Pylance workspace warnings, and a missing model import in the concurrency test.
