from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=160)
    category: str = Field(min_length=1, max_length=80)
    quantity: int = Field(ge=0)
    max_temperature: float
    expiry_date: datetime


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    category: str
    quantity: int
    max_temperature: float
    expiry_date: datetime
    created_at: datetime


class TemperatureAudit(BaseModel):
    current_temp: float


class StorageAuditRead(BaseModel):
    id: int
    product_id: int
    current_temp: float
    max_allowed: float
    status: str
    message: str
    created_at: datetime
