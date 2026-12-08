import json
import time

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from app.core.config import get_required
from app.db.database import get_db
from app.services.payment_webhook import apply_cashfree_event
from app.services.webhook_signature import is_fresh, verify_signature

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/cashfree")
async def cashfree_webhook(request: Request, db: Session = Depends(get_db)):
    # Read the exact bytes Cashfree sent. Parsing first would change them and break the signature.
    raw_body = await request.body()
    timestamp = request.headers.get("x-webhook-timestamp", "")
    received_signature = request.headers.get("x-webhook-signature", "")

    if not verify_signature(timestamp, raw_body, received_signature, get_required("CASHFREE_CLIENT_SECRET")):
        raise HTTPException(status_code=401, detail="Invalid signature.")
    if not is_fresh(timestamp, int(time.time() * 1000)):
        raise HTTPException(status_code=401, detail="Stale webhook.")

    # Only a verified body is parsed.
    event = json.loads(raw_body)
    outcome = await run_in_threadpool(apply_cashfree_event, db, event)

    # Return 200 for every verified event, even ignored ones, so Cashfree stops retrying.
    return {"received": True, "outcome": outcome}