from datetime import date, datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.auth_deps import require_admin
from app.db.database import get_db
from app.services.owner_summary import IST, daily_summary

router = APIRouter(prefix="/owner", tags=["owner"])


@router.get("/summary")
def summary(
    day: date | None = Query(default=None, description="Restaurant day, YYYY-MM-DD. Defaults to today."),
    restaurant_id: int = Depends(require_admin),
    db: Session = Depends(get_db),
):
    target = day or datetime.now(IST).date()
    return daily_summary(db, restaurant_id, target)