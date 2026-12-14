from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ShipmentCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    destination: str = Field(min_length=1, max_length=200)


class ShipmentStatusUpdate(BaseModel):
    status: Literal["packed", "in_transit", "delivered", "cancelled"]


class ShipmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tracking_number: str
    product_id: int
    quantity: int
    destination: str
    status: str
    created_at: datetime
    updated_at: datetime
