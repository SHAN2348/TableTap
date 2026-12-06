# TableTap: Progress Log

Last updated: 2026-12-06 (end of session 2)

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
- [x] Render, Vercel, Cloudinary accounts (from earlier project, reused)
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

### Module 3: Ordering and billing (complete, committed in session 2)
- [x] `app/services/billing.py`: `calculate_line_total`, `calculate_bill_total`, integer paise, input validation
- [x] `app/services/orders.py`: `place_order` reads prices from the database, locks the session row with `with_for_update()`, sets the add-on flag, snapshots prices into `order_items`, rolls back on any failure
- [x] `app/schemas/order.py`: request shape with no price field, quantity limits, minimum one item
- [x] `app/api/routes/orders.py`: `POST /api/sessions/{session_id}/orders`, returns 201; business-rule errors return 400
- [x] `app/main.py`: orders router registered
- [x] Verified in `/docs`:
  - First order returns `is_add_on: false`
  - Second order returns `is_add_on: true`
  - Sold-out item returns 400 and names the item
- [x] Verified in Neon: `order_items` stores the price snapshot (Masala Dosa 6000, Chicken Biryani 18000)
- [x] `tests/test_billing.py`: 5 tests pass
- [x] `pytest.ini` added so tests can import `app`

## In progress

Nothing in progress.

## Remaining

| Module | Phase | Work |
|---|---|---|
| 3 (leftovers) | 2 | Running-bill endpoint (`GET /api/sessions/{id}/bill`); concurrency test for the row lock |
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
- [ ] Test data in Neon (restaurant 1, table T1 with token `test-token-t1`, and the test session and orders) is for development only; clear it before deployment

## Notes from this session
- Files created with `code <path>` from the wrong folder land in the root `app\`. Always run `code` from inside `backend` for backend files.
- Pylance warnings about unresolved `app.` imports mean the editor's workspace root is wrong. Open `backend` as the folder, or confirm the file location.
- Commands in PowerShell differ from Command Prompt. `type nul > file` fails in PowerShell. Use `New-Item -ItemType File`.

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
4. Pick up with the running-bill endpoint in `app\services\billing.py` and `app\api\routes\orders.py`, then start Module 4.

## Session log
- **2026-12-05 (session 1):** Environment set up, accounts verified, repository created and pushed. Modules 1 and 2 completed. Module 3 started with the billing calculation.
- **2026-12-06 (session 2):** Module 3 completed: order placement service with row locking, order schema and endpoint, add-on logic, sold-out handling, price snapshots, and billing tests. Fixed Windows path problems, the pytest import path, and Pylance workspace warnings.
