from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    auth,
    kitchen,
    menu,
    orders,
    owner,
    owner_menu,
    owner_summary,
    payments,
    service_requests,
    tables,
    webhooks,
)

app = FastAPI(title="TableTap API", version="0.1.0")

# Lets the local React app (Vite's default port) call this API from the browser.
# Add the Vercel address here in Module 11.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(menu.router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(service_requests.router, prefix="/api")
app.include_router(kitchen.router, prefix="/api")
app.include_router(payments.router, prefix="/api")
app.include_router(webhooks.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(tables.router, prefix="/api")
app.include_router(owner.router, prefix="/api")
app.include_router(owner_menu.router, prefix="/api")
app.include_router(owner_summary.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}