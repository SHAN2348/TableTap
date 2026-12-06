# DineQR — Project Blueprint
**QR-Based Self-Ordering & Table Payment Platform**

---

## 1. Project Overview & Problem Statement
* **Project Name:** DineQR (QR-Based Self-Ordering & Table Payment Platform)
* **Target Market:** Small-to-mid-sized restaurants in towns and villages.
* **Core Problem:** Waiters currently walk table-to-table one by one to take orders, relay add-ons, and bring paper bills, requiring heavy manpower and slowing down service.
* **Core Solution:** Every table gets a static QR code. Customers scan it with their phone browser (no app download, no login), place initial and add-on orders directly to the kitchen, request table service silently, and pay digitally or by cash—allowing 1–2 runners to easily manage 15–20 tables.

---

## 2. Core Features by User Role

### A. Customer Mobile Web App (Zero-App, No Login Required)
* **Instant QR Scan & Table Lock:** Scanning the QR opens the restaurant menu locked to that specific table, protected by a **4-digit Table PIN** (printed on the table stand) to prevent prank orders from outside.
* **Multi-Language Toggle:** One-tap switch between **English** and **Local Languages (Telugu / Hindi)** so local diners of all ages can browse and order comfortably.
* **Smart Menu & Filters:** Category tabs, **Veg / Non-Veg filter**, "Bestseller" badges, and automatic hiding of out-of-stock dishes.
* **Running Tab (Add-On Orders):** Customers do not pay per item. Dining opens one active table session where they can place an initial order and later tap **"Order More / Add-On Items"** to add extra rotis, beverages, or dishes to the exact same running bill.
* **Live Order Status Tracker:** Real-time progress bar on the customer's phone (`Order Sent` → `Cooking in Kitchen` → `Ready / On the Way`).
* **Quick Service Call Buttons:** One-tap silent alerts sent to staff: **Request Water**, **Clean Table**, and **Call Waiter**.
* **Flexible Checkout:**
  * **Pay Online (UPI / Cards / NetBanking):** Instant digital payment with an automated digital receipt.
  * **Pay Cash at Counter:** Alerts the cashier desk with the table number and exact bill total.

### B. Kitchen Display System (KDS) — Tablet / Laptop Screen
* **Real-Time Order Queue:** New orders appear instantly with an audio chime—no manual refreshing needed.
* **New Order vs. Add-On Highlighting:** Clearly badges tickets as a **New Table Order** or an **Add-On Order** so chefs can prioritize fast add-ons for tables already eating.
* **Live Service Alerts:** Displays incoming table requests (e.g., *"Table 4 needs Water"*) with a dismiss button once handled.
* **One-Tap Status Progression:** Kitchen staff update orders from `Pending` → `Preparing` → `Served`, updating the customer's screen live.

### C. Owner / Cashier Admin Dashboard (Protected Login)
* **Live Floor Map:** Visual grid of all tables color-coded by status: **Available** (Green), **Occupied / Active Bill** (Yellow), and **Cash Payment Pending** (Red), with a one-click **"Mark Cash Paid & Close Table"** button.
* **Table & Printable QR Generator:** Add/remove tables, set or change 4-digit table PINs, and generate printable QR codes.
* **Menu & Stock Manager:** Add/edit dishes, update prices, manage bilingual names, and toggle items **In-Stock / Sold-Out** immediately during busy hours.
* **Daily Sales & Analytics:** Track daily revenue, total orders, UPI vs. Cash breakdown, and top-selling dishes.

---

## 3. Database & Data Architecture Plan
The system uses a clean relational database structure built around 8 core entities:

1. **Restaurants:** Store details and owner login credentials.
2. **Restaurant Tables:** Table numbers, unique QR tokens, 4-digit security PINs, and current occupancy status.
3. **Menu Items:** Dish names (English + Local), descriptions, prices, categories, Veg/Non-Veg tags, Bestseller flags, and availability status.
4. **Table Sessions:** Tracks a customer group's entire meal from start to finish (`Active`, `Cash Pending`, `Closed`) and calculates the running bill total.
5. **Orders:** Individual batches placed within a session (tracks whether it is an initial order or an add-on, plus kitchen status).
6. **Order Items:** Specific dishes, quantities, and locked-in prices for each order.
7. **Service Requests:** Logs water, cleaning, and waiter requests per table (`Open` vs. `Resolved`).
8. **Payments:** Records transaction amounts, payment method (Online vs. Cash), payment gateway reference IDs, signature verification, and payment status.

---

## 4. 100% Free-Tier Tech Stack & Deployment Plan (₹0 Cost)

| Layer | Technology | Hosting / Service | Free-Tier Details & Benefits |
| :--- | :--- | :--- | :--- |
| **Frontend** | React.js (Vite) + Tailwind CSS | **Vercel** | Fast mobile 4G loading and unlimited static deployments. |
| **Backend API** | Python (FastAPI) | **Render** | Lightweight RAM usage + native WebSockets for live kitchen/customer sync. |
| **Keep-Alive Monitor** | HTTP Health Ping (`/health`) | **UptimeRobot** | Pings backend every 10 mins during restaurant hours to prevent sleep spin-down. |
| **Database** | Serverless PostgreSQL | **Neon** | Sleeps after 5 mins of idle time; auto-wakes in ~1 sec with no 7-day pausing. |
| **Payment Gateway** | UPI / Cards / NetBanking | **Razorpay** | Free Developer Account in Test Mode with webhook signature verification. |
| **Image Storage** | Food Photo Hosting | **Cloudinary** | Stores and auto-compresses dish images on the free tier. |

---

## 5. Phased Execution Plan
* **Phase 1 — Foundation & Database:** Set up the project workspace, connect Neon PostgreSQL, create all 8 database tables, and load sample restaurant menu data.
* **Phase 2 — Backend APIs & Real-Time Engine:** Build customer ordering APIs, running tab logic, WebSocket channels for live kitchen alerts, Razorpay payment verification, and admin endpoints.
* **Phase 3 — Customer Mobile App:** Build the mobile-first QR menu, PIN gate, bilingual switcher, add-on cart, live order tracker, service buttons, and checkout screen.
* **Phase 4 — Kitchen & Admin Dashboards:** Build the live Kitchen Display with sound alerts and the Owner Dashboard with the floor map, QR generator, and sales analytics.
* **Phase 5 — Free Cloud Deployment:** Push code to GitHub, deploy backend to Render, connect Neon and Razorpay keys, deploy frontend to Vercel, and configure UptimeRobot.

---

## 6. Future Upgrade Path (Multi-Restaurant SaaS)
* **Version 1 (Prototype):** Built for a single restaurant so you can launch, test with a real local eatery, and showcase it in your portfolio quickly.
* **Version 2 (Multi-Restaurant SaaS Expansion):** Because every core database table is already linked to a `Restaurant ID`, upgrading later simply requires adding a **Restaurant Owner Registration/Onboarding flow**, **Super-Admin controls**, and **per-restaurant Razorpay payout routing** so multiple town and village restaurants can sign up and run independently on your platform.
