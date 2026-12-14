import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String

from core.database import Base


class ProductModel(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(80), unique=True, index=True, nullable=False)
    name = Column(String(160), nullable=False)
    category = Column(String(80), nullable=False)
    quantity = Column(Integer, default=0, nullable=False)
    max_temperature = Column(Float, nullable=False)
    expiry_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)


class StorageAuditModel(Base):
    __tablename__ = "storage_audits"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    current_temp = Column(Float, nullable=False)
    status = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
