from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.security import decode_table_token
from app.db.database import get_db
from app.schemas.table import TableUnlockRequest
from app.services import table_pin, table_session

router = APIRouter(prefix="/tables", tags=["tables"])


@router.post("/unlock")
async def unlock_table(payload: TableUnlockRequest, db: Session = Depends(get_db)):
    try:
        # The check does blocking database and hashing work, so run it in a thread.
        token = await run_in_threadpool(
            table_pin.unlock_table, db, payload.qr_token, payload.pin
        )
    except table_pin.TableNotFound:
        raise HTTPException(status_code=404, detail="Table not found.")
    except table_pin.TableLocked as exc:
        minutes = max(1, -(-exc.seconds_left // 60))  # round up to whole minutes
        raise HTTPException(
            status_code=429,
            detail=f"Too many wrong PINs. Try again in {minutes} minute(s).",
            headers={"Retry-After": str(exc.seconds_left)},
        )
    except table_pin.WrongPin:
        raise HTTPException(status_code=401, detail="Wrong PIN.")

    # A correct PIN opens the table's bill, or joins the bill that is already open.
    table_id = decode_table_token(token)
    try:
        session_id = await run_in_threadpool(table_session.get_or_open_session, db, table_id)
    except table_pin.TableNotFound:
        raise HTTPException(status_code=404, detail="Table not found.")
    except table_session.SessionBlocked as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    return {"access_token": token, "token_type": "bearer", "session_id": session_id}