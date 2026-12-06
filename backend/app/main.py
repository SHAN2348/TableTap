from fastapi import FastAPI

from app.api.routes import menu, orders

app = FastAPI(title="TableTap API", version="0.1.0")
# router 
app.include_router(menu.router, prefix="/api")
app.include_router(orders.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}