# TableTap: Progress Log

Last updated: 2026-12-05 (end of session 1)

---

## Done

### Environment and accounts
- [x] Windows 10 setup: Python 3.14.7, Node 24.21.0, Git 2.56.0
- [x] Project folder `C:\Users\hp\Documents\tableTap` (renamed from `dineqr`)
- [x] Git repository: `https://github.com/SHAN2348/TableTap`
- [x] Backend virtual environment in `backend\.venv`
- [x] Backend packages: fastapi, uvicorn, sqlalchemy, psycopg[binary], python-dotenv
- [x] `backend/requirements.txt` generated with `pip freeze`
- [x] `.gitignore` excludes `.venv`, `.env`, `__pycache__`, `node_modules`
- [x] Neon PostgreSQL project created, connection string in `backend/.env`
- [x] Render and Vercel accounts (from earlier project, reused)
- [x] Cloudinary account (from earlier project, reused)
- [x] GitHub account

### Module 1: Database (complete, committed as `be64da8`)
- [x] `app/db/database.py`: engine with `pool_pre_ping`, shared `Base`
- [x] Eight SQLAlchemy models in `app/models/`:
  - `restaurant.py`, `restaurant_table.py`, `menu_item.py`, `table_session.py`
  - `order.py`, `order_item.py`, `service_request.py`, `payment.py`
- [x] Integrity rules in the database: CHECK constraints on status values, positive quantities and amounts, unique QR and table labels, unique Razorpay payment ID
- [x] `app/db/init_db.py` creates all tables in Neon
- [x] Verified: all 8 tables visible in the Neon console

### Module 2: Menu API (complete, committed as `42e7631`)
- [x] `app/db/database.py`: `SessionLocal` and `get_db()` dependency
- [x] `app/main.py`: FastAPI app, `/health` endpoint, menu router at `/api`
- [x] `app/api/routes/menu.py`: `GET /api/menu/{restaurant_id}` returns available dishes, sorted by category and name, prices in paise
- [x] Sample data in Neon: 1 restaurant (id 1), 5 menu items (one sold out)
- [x] Verified in `/docs`: 4 available dishes returned, sold-out dish hidden

## In progress

### Module 3: Ordering and billing
- [~] `app/services/billing.py`: `calculate_line_total`, `calculate_bill_total` (drafted in chat; not yet confirmed saved or committed)
- [ ] `app/services/orders.py`: place an order, read prices from the database, lock the session row for concurrent add-ons
- [ ] `app/api/routes/orders.py`: endpoints for placing an order and viewing the running bill
- [ ] Test the bill math with pytest (`backend/tests/`)

## Remaining

| Module | Phase | Work |
|---|---|---|
| 3 (in progress) | 2 | Ordering and billing: services, row locking, endpoints, tests |
| 4 | 2 | WebSocket kitchen channel with reconnect and missed-order sync |
| 5 | 2 | Razorpay order creation and idempotent webhook verification |
| 6 | 2 | Table PIN gate with rate limiting, session token, admin login (hashed passwords, JWT) |
| 7 | 3 | Customer app: QR menu, PIN gate, bilingual switcher |
| 8 | 3 | Cart, order tracker, service buttons, checkout |
| 9 | 4 | Kitchen display with sound alerts and status flow |
| 10 | 4 | Owner dashboard: floor map, QR generator, menu manager, analytics |
| 11 | 5 | Deploy backend (Render), frontend (Vercel), UptimeRobot keep-alive |
| 12 | 5 | End-to-end test: real order, Razorpay test payment |

## Accounts still to create
- [ ] UptimeRobot (Phase 5, Module 11)
- [ ] Razorpay test mode (Module 5)

## Open items
- [ ] Confirm `billing.py` is saved in `backend\app\services\`
- [ ] Commit and push Module 3 work when it's complete
- [ ] Add a seed script before deployment, so the sample menu isn't lost when the database is recreated

## How to resume next session
1. Open PowerShell and go to the backend:
   ```
   cd C:\Users\hp\Documents\tableTap\backend
   .\.venv\Scripts\Activate.ps1
   ```
2. Start the server to confirm everything still works:
   ```
   uvicorn app.main:app --reload
   ```
   Then open `http://127.0.0.1:8000/docs`.
3. Pick up at Module 3, file `app\services\orders.py`, after confirming `billing.py` is saved.

## Session log
- **2026-12-05 (session 1):** Environment set up, accounts verified, repository created and pushed. Modules 1 and 2 completed and verified. Module 3 started with the billing calculation.
