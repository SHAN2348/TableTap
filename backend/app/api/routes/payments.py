import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.table_auth import require_table_session
from app.db.database import get_db
from app.services import payments as payment_service
from app.services.orders import OrderError

router = APIRouter(prefix="/sessions", tags=["payments"])


class OnlinePaymentRequest(BaseModel):
    # Cashfree needs a phone number. Allow an optional + and 10 to 15 digits.
    customer_phone: str = Field(pattern=r"^\+?\d{10,15}$")


@router.post("/{session_id}/payments/online", status_code=201)
async def create_online_payment(
    session_id: int,
    payload: OnlinePaymentRequest,
    db: Session = Depends(get_db),
    _: int = Depends(require_table_session),
):
    try:
        # The service does blocking database and network work, so run it in a thread.
        return await run_in_threadpool(
            payment_service.start_online_payment,
            db,
            session_id,
            payload.customer_phone,
        )
    except OrderError as exc:
        status = 404 if "not found" in str(exc) else 400
        raise HTTPException(status_code=status, detail=str(exc))
    except httpx.HTTPError:
        # Cashfree rejected the request or could not be reached. That is a gateway problem (502),
        # not a bug in our server (500). Don't pass the gateway's error text to the client.
        raise HTTPException(
            status_code=502,
            detail="Payment gateway is unavailable. Please try again.",
        )