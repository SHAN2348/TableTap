from fastapi import FastAPI

from app.api.routes import auth, kitchen, menu, orders, payments, tables, webhooks

app = FastAPI(title="TableTap API", version="0.1.0")
# router 
app.include_router(menu.router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(kitchen.router, prefix="/api")
app.include_router(payments.router, prefix="/api")
app.include_router(webhooks.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(tables.router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "ok"}