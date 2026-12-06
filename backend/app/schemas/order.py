from pydantic import BaseModel, Field


class OrderItemIn(BaseModel):
    menu_item_id: int = Field(gt=0)
    quantity: int = Field(gt=0, le=50)


class OrderCreate(BaseModel):
    items: list[OrderItemIn] = Field(min_length=1, max_length=50)

from typing import Literal

# schema for the status request.
class OrderStatusUpdate(BaseModel):
    kitchen_status: Literal["pending", "preparing", "served"]