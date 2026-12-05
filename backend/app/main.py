from fastapi import FastAPI

from app.api.routes import menu

app = FastAPI(title="TableTap API", version="0.1.0")

app.include_router(menu.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok"}