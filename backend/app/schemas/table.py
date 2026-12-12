from pydantic import BaseModel, Field


class TableUnlockRequest(BaseModel):
    # The QR code carries qr_token. The PIN is typed by the customer.
    # Both go in the body, not the URL, so they stay out of server logs.
    qr_token: str = Field(min_length=8, max_length=64)
    pin: str = Field(pattern=r"^\d{4}$")