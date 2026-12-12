from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.security import create_admin_token, create_kitchen_token, verify_password
from app.db.database import get_db
from app.models.restaurant import Restaurant
from app.services import admin_login as admin_login_service


router = APIRouter(prefix="/auth", tags=["auth"])


class AdminLogin(BaseModel):
    owner_email: str
    password: str


def _password_matches(plain: str, stored_hash: str) -> bool:
    try:
        return verify_password(plain, stored_hash)
    except Exception:
        # A malformed stored hash counts as a failed login, never a crash.
        return False


@router.post("/admin/login")
async def admin_login(payload: AdminLogin, db: Session = Depends(get_db)):
    try:
        # The check does blocking database and hashing work, so run it in a thread.
        restaurant_id = await run_in_threadpool(
            admin_login_service.check_admin_login, db, payload.owner_email, payload.password
        )
    except admin_login_service.AdminLoginFailed:
        # One message for every failure. It doesn't reveal which emails have accounts,
        # or whether an account is locked.
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    return {
        "access_token": create_admin_token(restaurant_id),
        "token_type": "bearer",
        "restaurant_id": restaurant_id,
    }


# Kitchen
class KitchenLogin(BaseModel):
    restaurant_id: int
    password: str


@router.post("/kitchen/login")
def kitchen_login(payload: KitchenLogin, db: Session = Depends(get_db)):
    restaurant = db.query(Restaurant).filter(Restaurant.id == payload.restaurant_id).one_or_none()

    # The same error for a missing restaurant, a missing kitchen password, and a wrong password.
    if (
        restaurant is None
        or not restaurant.kitchen_password_hash
        or not _password_matches(payload.password, restaurant.kitchen_password_hash)
    ):
        raise HTTPException(status_code=401, detail="Invalid kitchen password.")

    return {
        "access_token": create_kitchen_token(restaurant.id),
        "token_type": "bearer",
        "restaurant_id": restaurant.id,
    }