# TableTap: Project Description

**QR-based self-ordering and table payment platform for small restaurants in towns and villages.**
Working name was DineQR; renamed to TableTap on 2026-12-05.

---

## 1. Problem

- Waiters walk from table to table to take orders, relay add-ons, and bring paper bills.
- This needs many staff, and it slows table turnover.

## 2. Solution

- Every table has a static QR code.
- A customer scans it with a phone browser. No app download, no login.
- The customer places initial and add-on orders, calls for service silently, and pays online or in cash.
- One or two runners can then manage 15 to 20 tables.

## 3. Users and Features

### A. Customer web app (mobile-first, no login)
- **Table lock with PIN:** the QR opens the menu for one table. A 4-digit PIN (printed on the table stand) blocks prank orders from outside.
- **Language toggle:** English and Telugu/Hindi.
- **Menu:** category tabs, Veg/Non-Veg filter, Bestseller badges, sold-out dishes hidden.
- **Running tab:** one session per meal. "Order More" adds items to the same bill.
- **Live status:** Order Sent, Cooking in Kitchen, Ready / On the Way.
- **Service buttons:** Request Water, Clean Table, Call Waiter.
- **Checkout:** pay online (UPI, cards, NetBanking) with a receipt, or select Pay Cash at Counter.

### B. Kitchen Display System (tablet or laptop)
- Live order queue with a sound alert, over WebSockets.
- Tickets badged as New Table Order or Add-On Order.
- Live service alerts, dismissed once handled.
- One-tap status flow: Pending, Preparing, Served.

### C. Owner / cashier dashboard (protected login)
- Floor map: Available (green), Occupied (yellow), Cash Pending (red), with "Mark Cash Paid & Close Table".
- Table management and printable QR generator. Set or rotate PINs.
- Menu manager: prices, bilingual names, In-Stock / Sold-Out toggle.
- Daily sales: revenue, order count, UPI vs. Cash split, top dishes.

## 4. Data Model (8 tables, all PostgreSQL)

| Table | Purpose |
|---|---|
| `restaurants` | Restaurant details and owner login |
| `restaurant_tables` | Table labels, QR tokens, PINs, status |
| `menu_items` | Dishes, English and local names, price in paise, veg flag, availability |
| `table_sessions` | One customer group's meal: `active`, `cash_pending`, `closed` |
| `orders` | One batch within a session, with an add-on flag and kitchen status |
| `order_items` | Dish, quantity, and the price locked at order time |
| `service_requests` | Water, cleaning, and waiter requests: `open`, `resolved` |
| `payments` | Amount, method (online or cash), gateway IDs, signature check, status |

Every table is linked to a `restaurant_id`. That keeps the future multi-restaurant upgrade simple.

## 5. Technology Stack (free tier, Rs 0)

| Layer | Technology | Host |
|---|---|---|
| Frontend | React + Vite + Tailwind CSS | Vercel |
| Backend API | Python 3.14, FastAPI, WebSockets, SQLAlchemy | Render |
| Database | PostgreSQL (serverless) | Neon |
| Keep-alive | UptimeRobot pings `/health` | UptimeRobot |
| Payments | Razorpay, test mode | Razorpay |
| Images | Cloudinary | Cloudinary |

**Purpose of this project:** a demo of a working model, built on free tiers only.

## 6. Project Structure

```
tableTap/
├── README.md
├── .gitignore
├── backend/
│   ├── app/
│   │   ├── main.py           app creation and router registration
│   │   ├── core/            config and security (Phase 2)
│   │   ├── db/              database.py (engine, sessions, Base)
│   │   ├── models/          one file per table
│   │   ├── schemas/         request and response shapes (Phase 2)
│   │   ├── api/routes/      one file per resource
│   │   ├── services/        business logic (bill totals, order placement)
│   │   └── realtime/        WebSocket manager (Phase 2)
│   ├── tests/
│   ├── requirements.txt
│   └── .env                 secrets, never committed
├── frontend/
│   └── src/
│       ├── api.js
│       ├── components/
│       └── pages/
│           ├── customer/
│           ├── kitchen/
│           └── admin/
└── docs/
    ├── PROJECT.md
    └── PROGRESS.md
```

**Rule:** one job per folder. Routes accept requests and return responses. Services do the calculations. Models describe tables. Nothing mixes these jobs.

## 7. Engineering Rules

1. **The server calculates every total.** The browser sends item IDs and quantities only.
2. **Money is stored as integer paise.** Rs 250 is `25000`. No floats.
3. **Prices are locked per order item** at the moment of ordering.
4. **Payments are confirmed only by a verified Razorpay webhook** (HMAC signature). The redirect page never marks a payment as paid.
5. **Webhooks are idempotent.** A unique constraint on the gateway payment ID stops duplicate payments.
6. **Concurrent orders are locked.** The session row is locked inside a transaction while items are added.
7. **Session states are enforced.** Allowed transitions: `active → cash_pending → closed`, and `active → closed` for online payments.
8. **Admin passwords are hashed** (bcrypt or argon2). Login uses short-lived JWTs.
9. **The table PIN is rate-limited.** After a correct PIN, a signed session token is issued.
10. **Live updates recover from disconnects.** The kitchen screen reconnects and fetches missed orders.
11. **Tests cover totals and webhook verification** before deployment.

## 8. Improvements Identified in Review

| Item | Why it matters | Planned in |
|---|---|---|
| Server-side totals only | Stops price tampering from the browser | Module 3 |
| Webhook-only payment confirmation | The redirect can be faked or lost | Module 5 |
| Idempotent webhook handling | Razorpay retries deliveries | Module 5 |
| Row lock on session during add-ons | Two phones adding at once would corrupt the bill | Module 3 |
| Rate-limited PIN with session token | A 4-digit PIN has only 10,000 values | Module 6 |
| Explicit session state transitions | Prevents invalid jumps such as closing an unpaid bill | Module 3 |
| Hashed admin passwords and JWT | Protects owner accounts | Module 6 |
| Auto-reconnect and missed-order sync | Free hosting sleeps and drops connections | Module 4 |
| Automated tests | Catches money bugs before deployment | Ongoing, starting Module 3 |
| Real-restaurant hosting budget | Free hosts sleep; a live restaurant needs a small paid plan | Note for later |

## 9. Honest Limits of the Free Stack

- **Render** free instances sleep after inactivity, and the first request after sleep is slow. UptimeRobot reduces this but doesn't remove it.
- **Neon** free storage is limited (0.5 GB), which is ample for a demo.
- **Razorpay test mode** can't take real money. Live mode needs business KYC and charges a per-transaction fee.
- **The 4-digit PIN** is only a convenience barrier, not a security boundary.

This is a demo and portfolio project. A restaurant serving real customers nightly should use a paid hosting plan.

## 10. Future Upgrade: Multi-Restaurant SaaS

- Add a restaurant owner onboarding flow.
- Add super-admin controls.
- Add per-restaurant Razorpay payout routing.
- The schema already supports this, because every table has `restaurant_id`.

## 11. Phases and Modules

| Phase | Modules | Goal |
|---|---|---|
| 1. Foundation and database | 1 | Models and tables in Neon |
| 2. Backend APIs and real-time | 2, 3, 4, 5, 6 | Menu, orders, live kitchen, payments, admin |
| 3. Customer app | 7, 8 | QR menu, cart, tracker, checkout |
| 4. Kitchen and admin dashboards | 9, 10 | Kitchen display, owner dashboard |
| 5. Deployment | 11, 12 | Live backend, frontend, keep-alive, end-to-end test |

Module 3 covers ordering and billing. Module 4 adds live updates. Module 5 adds Razorpay. Module 6 adds PIN and admin login.

## 12. Working Conventions

- Environment: Windows 10, PowerShell, VS Code.
- Python virtual environment in `backend\.venv`, activated with `.\.venv\Scripts\Activate.ps1`.
- Run the API from `backend` with `uvicorn app.main:app --reload`.
- Commit at the end of each module with a message like `Module N: description`.
- Each module is taught one file at a time, with an explanation of the design decisions.
