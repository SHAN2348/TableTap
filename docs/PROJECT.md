# TableTap: Project Description and Plan

**QR-based self-ordering and table payment platform for small restaurants in towns and villages.**

Working name was DineQR. Renamed to TableTap on 2026-12-05.

Last updated: 2026-12-30 (after PR #11).

---

## 1. Problem

- Waiters walk table to table one by one to take orders, relay add-ons, and bring paper bills.
- This needs heavy manpower and slows table turnover.

## 2. Solution

- Every table has a static QR code.
- A customer scans it with their phone browser. No app download, no customer login.
- The customer places initial and add-on orders directly to the kitchen.
- The customer requests table service silently (water, cleaning, waiter).
- The customer pays digitally or by cash.
- One or two runners can manage 15 to 20 tables effortlessly.

## 3. Target Market

- Small-to-mid-sized restaurants in towns and villages.

---

## 4. Features by User Role

### A. Customer Mobile Web App (zero app, no login required)

- **Instant QR scan and table lock:** scanning the QR opens the menu locked to that table. A 4-digit Table PIN, printed on the table stand, prevents prank orders from outside.
- **Multi-language toggle:** one-tap switch between English and local languages (Telugu and Hindi), so diners of all ages can browse and order comfortably. *One local name per dish for now. Telugu and Hindi fields not decided.*
- **Smart menu and filters:** category tabs, Veg / Non-Veg filter, "Bestseller" badges, and automatic hiding of out-of-stock dishes. *Hides sold-out dishes. Category tabs, filters and badges are not built yet.*
- **Running tab (add-on orders):** customers do not pay per item. One active table session covers the meal. The customer places an initial order and later taps "Order More / Add-On Items" to add rotis, beverages, or dishes to the same running bill.
- **Live order status tracker:** a real-time progress bar on the customer's phone: Order Sent, Cooking in Kitchen, Ready / On the Way.
- **Quick service call buttons:** one-tap silent alerts to staff: Request Water, Clean Table, Call Waiter.
- **Flexible checkout:**
  - **Pay online** (UPI, cards, NetBanking) through Cashfree, with an automated digital receipt. *Digital receipt not built.*
  - **Pay cash at counter:** alerts the cashier desk with the table number and the exact bill total.

### B. Kitchen Display System (KDS), tablet or laptop screen

- **Real-time order queue:** new orders appear instantly with an audio chime. No manual refresh.
- **New order vs. add-on highlighting:** tickets are badged as New Table Order or Add-On Order, so chefs prioritize fast add-ons for tables already eating. *Badges not confirmed in the current screen.*
- **Live service alerts:** incoming table requests, such as "Table 4 needs Water", with a dismiss button once handled.
- **One-tap status progression:** kitchen staff update orders from Pending to Preparing to Served. The customer's screen updates live.

### C. Owner / Cashier Admin Dashboard (protected login)

- **Live floor map:** a visual grid of all tables, color-coded:
  - Available (green)
  - Occupied / active bill (yellow)
  - Cash payment pending (red). *The "cash pending" status is shown but no screen sets it yet.*
  - One-click "Mark Cash Paid and Close Table" button
  - Cancel button for an online payment that is still waiting
  - QR code per table (built in the browser from the table's QR token)
- **Table and printable QR generator:** add or remove tables, set or rotate 4-digit table PINs, and generate printable QR codes.
  - *Printable QR sheet: done.*
  - *Add or remove tables: not built.*
  - *Set or rotate table PINs: not built.* PINs are stored as hashes, so the owner needs a screen to set them.
- **Menu and stock manager:** add and edit dishes, update prices, manage bilingual names, and toggle items In-Stock / Sold-Out immediately during peak hours.
  - *Done: add dish, edit price, sold-out toggle.*
  - *Not built: editing names and bilingual names from the screen, and bestseller toggle.* The API already supports them.
- **Daily sales and analytics:** daily revenue, total orders, UPI vs. cash breakdown, and top-selling dishes.
  - *Done: daily revenue, online vs. cash, bills paid.*
  - *Not built: total order count and top-selling dishes.*

---

## 5. Database and Data Architecture

PostgreSQL, built around 8 core tables. Every table links to a `restaurant_id`.

| # | Table | Stores |
|---|---|---|
| 1 | `restaurants` | Store details, address, owner login credentials |
| 2 | `restaurant_tables` | Table numbers, unique QR tokens, 4-digit security PINs (hashed), current occupancy status |
| 3 | `menu_items` | Dish names (English and local), descriptions, prices, categories, Veg/Non-Veg tags, Bestseller flags, availability |
| 4 | `table_sessions` | One customer group's whole meal: Active, Cash Pending, Closed. Running bill total |
| 5 | `orders` | Individual batches placed in a session. Initial vs. add-on flag, kitchen status |
| 6 | `order_items` | Dishes, quantities, and the prices locked in at the time of ordering |
| 7 | `service_requests` | Water, cleaning, and waiter requests per table: Open vs. Resolved |
| 8 | `payments` | Amount, payment method (online or cash), gateway order and payment IDs, signature verification, status |

---

## 6. Technology Stack (100% free tier, Rs 0)

| Layer | Technology | Hosting or service | Free-tier notes |
|---|---|---|---|
| Frontend | React.js (Vite) and Tailwind CSS, `qrcode.react` for QR codes | Vercel | Unlimited deployments, global CDN, fast mobile 4G loading |
| Backend API | Python 3.14, FastAPI, WebSockets, SQLAlchemy | Render | 750 free hours a month. UptimeRobot pings every 10 minutes during restaurant hours to prevent sleep delays |
| Database | Serverless PostgreSQL | Neon | 0.5 GB storage. Sleeps after 5 minutes idle, auto-wakes in about 1 second. No 7-day pausing. SQLAlchemy connection pre-ping |
| Keep-alive monitor | HTTP health ping on `/health` | UptimeRobot | Keeps the backend from spinning down during service hours |
| Payment gateway | Cashfree Payments, sandbox (test) environment | Cashfree | Free sandbox with `TEST_`-style test credentials and webhook signature verification. No live KYC needed for testing |
| Image storage | Food photos, optimized | Cloudinary | 25 GB free storage and bandwidth. Auto-compresses dish images. *Not yet connected.* |

**Payment gateway note (2026-12-06):** the original plan used Razorpay test mode. Razorpay's signup asked for a PAN, which the owner did not want to provide, so the payment gateway was switched to Cashfree's sandbox. Only the gateway changed. The payment features, the data model, and the rules are the same.

---

## 7. Phased Execution Plan

| Phase | Modules | Goal |
|---|---|---|
| 1. Foundation and database | 1 | Set up workspace, connect Neon PostgreSQL, create all 8 tables, load sample menu data |
| 2. Backend APIs and real-time engine | 2, 3, 4, 5, 6 | Customer ordering APIs, running-tab logic, WebSocket channels for live kitchen alerts, payment verification, admin endpoints |
| 3. Customer mobile app | 7, 8 | Mobile-first QR menu, PIN gate, bilingual switcher, add-on cart, live order tracker, service buttons, checkout |
| 4. Kitchen and admin dashboards | 9, 10 | Kitchen display with sound alerts, owner dashboard with floor map, QR generator, sales analytics |
| 5. Free cloud deployment | 11, 12 | Push code to GitHub, deploy backend to Render, connect Neon and the payment keys, deploy frontend to Vercel, configure UptimeRobot, end-to-end test |

### Module list

| Module | Phase | Work |
|---|---|---|
| 1 | 1 | Database models and table creation (done) |
| 2 | 2 | Menu API and health check (done) |
| 3 | 2 | Ordering, running bill, row locking, add-on logic, tests (done) |
| 4 | 2 | Live kitchen channel, status updates, catch-up sync. Backend done. Browser reconnect loop in Module 9 |
| 5 | 2 | Payments with Cashfree sandbox: order creation, idempotent webhook verification, cancel path for stuck payments (done). Real webhook signing key is set in deployment |
| 6 | 2 | Table PIN gate with lockout and table token (done). Admin login with hashed passwords, JWT, and lockout (done). Kitchen socket and status endpoints require a token (done) |
| 7 | 3 | Backend: open a table session on unlock, require the table token on ordering and payment routes. Then the customer app: QR menu, PIN gate, bilingual switcher (done) |
| 8 | 3 | Cart, order tracker, service buttons, checkout (Cashfree checkout in the browser) (done) |
| 9 | 4 | Kitchen display with sound alerts, status buttons, browser reconnect loop calling the catch-up endpoint (done) |
| 10 | 4 | Owner dashboard (done, parts 1–6): floor map and cash close, cancel stuck payments, owner menu API, daily summary, owner screen with login, floor map, QR codes and daily totals, menu manager UI, printable QR sheet. Not built: add or remove tables, set or rotate table PINs |
| 11 | 5 | Deploy backend (Render), frontend (Vercel), UptimeRobot keep-alive, plus agreed fixes (kitchen lockout, gateway timeout keeps payment pending, Vercel address in CORS, Alembic) |
| 12 | 5 | End-to-end test: real order, sandbox payment, cash close |

---

## 8. Engineering Rules (from the design review)

1. **The server calculates every total.** The browser sends item IDs and quantities only.
2. **Money is stored as integer paise.** Rs 250 is `25000`. No floats in storage. Conversion to rupees happens only at the gateway boundary.
3. **Prices are locked per order item** at the moment of ordering.
4. **A payment is confirmed only by a verified gateway webhook.** The customer's redirect back to our site never marks a bill paid.
5. **Webhook signatures are verified** (HMAC-SHA256 over timestamp plus the raw body, Base64-encoded, compared in constant time) before any event is processed.
6. **Webhooks are replay-protected.** Timestamps outside a 5-minute window are rejected.
7. **Webhooks are idempotent.** A unique constraint on the gateway payment ID stops duplicate payments, because gateways may deliver the same event twice.
8. **Concurrent orders are locked.** The session row is locked inside a transaction while items are added or a payment starts.
9. **Session states are enforced.** Allowed moves: `active` to `cash_pending` to `closed`, and `active` to `closed` for online payments.
10. **Kitchen statuses move one way.** Pending to Preparing to Served. Served orders can't go back.
11. **The table PIN locks after five wrong attempts for 15 minutes.** After a correct PIN, a signed table token (3 hours) is issued.
12. **Admin passwords are hashed** (Argon2, via pwdlib). Admin login uses short-lived JWTs and locks after five wrong passwords. Every owner route requires the admin token.
13. **Live updates recover from disconnects.** The kitchen screen reconnects and fetches missed orders.
14. **Tests cover money and webhooks** before deployment.
15. **Secrets stay in `.env`,** which Git ignores. Keys are never pasted into chat or committed.

---

## 9. Improvements Identified in Review

| Item | Why it matters | Planned in |
|---|---|---|
| Server-side totals only | Stops price tampering from the browser | Module 3 (done) |
| Webhook-only payment confirmation | A redirect can be faked or lost | Module 5 (done) |
| Verified webhook signature and replay window | Blocks forged or replayed payment events | Module 5 (done and tested) |
| Idempotent webhook handling | Gateways retry deliveries | Module 5 (done) |
| Row lock on session during add-ons and payment start | Two phones acting at once could corrupt the bill | Module 3 (done) and Module 5 (done) |
| Rate-limited PIN with table token | A 4-digit PIN has only 10,000 values | Module 6 (done) |
| Explicit session state transitions | Prevents invalid jumps, such as closing an unpaid bill | Module 3 (done) |
| Kitchen status moves one way | Prevents a finished order being reopened | Module 4 (done) |
| Hashed admin passwords and JWT | Protects owner accounts | Module 6 (done) |
| Auto-reconnect and missed-order sync | Free hosting sleeps and drops connections | Module 4 (backend done), Module 9 (browser, done) |
| Stuck online payments | An abandoned payment blocks cash close | Module 10 part 1 (cancel, done). Automatic expiry not built |
| Automated tests | Catches money and security bugs before deployment | Ongoing, from Module 3. Owner route tests still to add |
| Real-restaurant hosting budget | Free hosts sleep. A live restaurant needs a small paid plan | Note for later |

---

## 10. Honest Limits of the Free Stack

- **Render** free instances sleep after inactivity, and the first request after sleep is slow. UptimeRobot reduces this but does not remove it.
- **Neon** free storage is 0.5 GB. That's ample for a demo.
- **Cashfree sandbox** uses test credentials and simulated payments. No real money moves. Live payments need account activation with business documents and carry the gateway's transaction fees.
- **Real-time state lives in memory** on one server process. Several server processes would need a shared channel such as Redis.
- **The 4-digit PIN** is a convenience barrier, not a security boundary. It locks after five wrong attempts.
- **The kitchen screen, status endpoints and owner routes** require a login (done in Modules 6 and 10).
- **QR codes** point to the address the owner opens the dashboard on. A phone can scan them only after the app is deployed, not from `localhost`.

This is a demo and portfolio project, built entirely on free tiers. A restaurant serving real customers every night should budget for a paid hosting plan and an activated live payment account.

---

## 11. Future Upgrade: Multi-Restaurant SaaS

- **Version 1 (single-restaurant prototype):** built for one restaurant. Launch, test with a real local eatery, and showcase the product in a portfolio.
- **Version 2 (multi-restaurant SaaS):** every core table already links to `restaurant_id`. The upgrade adds:
  - a restaurant owner registration and onboarding flow
  - super-admin controls
  - per-restaurant payout routing through the payment gateway, so multiple restaurants can sign up and operate independently

---

## 12. Working Conventions

- Environment: Windows 10, PowerShell, VS Code.
- Python virtual environment in `backend\.venv`, activated with `.\.venv\Scripts\Activate.ps1`.
- Run the API from `backend` with `uvicorn app.main:app --reload`.
- Run the frontend from `frontend` with `npm run dev`.
- Run tests from `backend` with `pytest -v`.
- Editor files are created with `code <path>` from inside `backend` for backend files.
- Commit at the end of each module or slice with a message like `Module N: description`. No attribution lines.
- Each module is taught one file at a time, with the design decisions explained before the next file.
- Changes are given as complete files or exact edits in chat. The owner applies them by hand.
- Progress is recorded in `docs\PROGRESS.md` and this description in `docs\PROJECT.md`. Both are updated when a PR is merged.
- Project folder: `C:\Users\hp\Documents\tableTap`. GitHub: `https://github.com/SHAN2348/TableTap`.

---

## 13. Project Folder Structure

```
tableTap/
├── README.md
├── .gitignore
├── backend/
│   ├── app/
│   │   ├── main.py                 app creation and router registration
│   │   ├── core/
│   │   │   ├── config.py           get_required: settings that fail clearly when missing
│   │   │   ├── security.py         Argon2 hashing; admin, kitchen, and table JWT tokens
│   │   │   ├── kitchen_auth.py     kitchen token checks for HTTP routes and the WebSocket
│   │   │   ├── table_auth.py       table token check for ordering routes (Module 7)
│   │   │   └── auth_deps.py        require_admin: owner token check for all owner routes (Module 10)
│   │   ├── db/                     database.py: engine, sessions, Base; init_db.py
│   │   ├── models/                 one file per table (8 files)
│   │   ├── schemas/                order.py, table.py (PIN unlock), owner_menu.py (menu create and update)
│   │   ├── api/routes/             auth, kitchen, menu, orders, payments, tables, webhooks,
│   │   │                           service_requests, owner (floor, cash close, cancel),
│   │   │                           owner_menu (menu manager), owner_summary (daily totals)
│   │   ├── services/               billing, bill, orders, kitchen, payments, payment_webhook,
│   │   │                           cashfree, webhook_signature, table_pin, admin_login,
│   │   │                           table_session, kitchen_requests, service_requests,
│   │   │                           session_orders, owner (floor, cash close, cancel),
│   │   │                           owner_menu, owner_summary
│   │   └── realtime/               manager.py (WebSocket connections)
│   ├── scripts/                    send_test_webhook.py (local signed webhook test)
│   ├── tests/                      test_billing, test_concurrency, test_webhook_signature,
│   │                               test_table_pin, test_admin_login, test_customer_access,
│   │                               test_service_requests
│   ├── pytest.ini
│   ├── requirements.txt
│   └── .env                        secrets, never committed
├── frontend/
│   ├── package.json                includes qrcode.react (Module 10)
│   └── src/
│       ├── api.js                  every fetch call, customer, kitchen and owner
│       ├── App.jsx                 routes
│       ├── CartContext.jsx, cartState.js, useCart.js
│       ├── format.js               formatRupees
│       ├── kitchenSession.js       kitchen session in sessionStorage
│       ├── ownerSession.js         owner session in sessionStorage (Module 10)
│       ├── components/             PayBill, MenuItemCard
│       └── pages/
│           ├── Menu, Cart, OrderTracker, PinGate, PaymentResult
│           ├── KitchenLogin, KitchenScreen
│           ├── OwnerLogin          owner login
│           ├── OwnerDashboard      floor map, QR codes, daily totals
│           ├── OwnerMenu           menu manager: add dish, edit price, sold-out toggle
│           └── OwnerQrSheet        printable table QR codes
└── docs/
    ├── PROJECT.md
    └── PROGRESS.md
```

**Rule:** one job per folder. Routes accept requests and return responses. Services do the calculations and rules. Models describe tables. Nothing mixes these jobs.
