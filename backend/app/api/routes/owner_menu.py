from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.auth_deps import require_admin
from app.db.database import get_db
from app.schemas.owner_menu import MenuItemCreate, MenuItemUpdate
from app.services import owner_menu
from app.services.orders import OrderError

router = APIRouter(prefix="/owner/menu", tags=["owner menu"])


def _as_http_error(exc: OrderError) -> HTTPException:
    status = 404 if "not found" in str(exc) else 400
    return HTTPException(status_code=status, detail=str(exc))


@router.get("")
def list_menu(
    restaurant_id: int = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return owner_menu.list_menu(db, restaurant_id)


@router.post("", status_code=201)
async def create_item(
    payload: MenuItemCreate,
    restaurant_id: int = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return await run_in_threadpool(
        owner_menu.create_item, db, restaurant_id, payload.model_dump()
    )


@router.patch("/{item_id}")
async def update_item(
    item_id: int,
    payload: MenuItemUpdate,
    restaurant_id: int = Depends(require_admin),
    db: Session = Depends(get_db),
):
    # exclude_unset keeps fields the owner didn't send, so they stay as they were.
    changes = payload.model_dump(exclude_unset=True)
    try:
        return await run_in_threadpool(
            owner_menu.update_item, db, restaurant_id, item_id, changes
        )
    except OrderError as exc:
        raise _as_http_error(exc)