from typing import Literal

from pydantic import BaseModel


class ServiceRequestCreate(BaseModel):
    request_type: Literal["water", "cleaning", "waiter"]