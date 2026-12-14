from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.product import ProductModel, StorageAuditModel
from schemas.product_schema import ProductCreate


class InventoryService:
    @staticmethod
    def register_product(db: Session, product_data: ProductCreate) -> ProductModel:
        existing = db.query(ProductModel).filter(ProductModel.sku == product_data.sku).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="المنتج بهذا الرمز مسجل مسبقًا في النظام.",
            )
        db_product = ProductModel(**product_data.model_dump())
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product

    @staticmethod
    def audit_storage_conditions(db: Session, product_id: int, current_temp: float) -> dict:
        product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="المنتج غير موجود.")

        over_limit = current_temp > product.max_temperature
        audit = StorageAuditModel(
            product_id=product.id,
            current_temp=current_temp,
            status="ALERT" if over_limit else "NORMAL",
        )
        db.add(audit)
        db.commit()
        db.refresh(audit)
        result = {
            "id": audit.id,
            "product_id": product.id,
            "status": audit.status,
            "current_temp": current_temp,
            "max_allowed": product.max_temperature,
            "created_at": audit.created_at,
        }
        result["message"] = (
            f"تحذير: تجاوزت درجة الحرارة الحد المسموح للمنتج {product.name}."
            if over_limit
            else "حالة التخزين مطابقة للمعايير."
        )
        return result

    @staticmethod
    def damage_report(db: Session) -> dict:
        now = datetime.utcnow()
        expired = (
            db.query(ProductModel)
            .filter(ProductModel.expiry_date < now, ProductModel.quantity > 0)
            .all()
        )
        temperature_alerts = (
            db.query(StorageAuditModel)
            .filter(StorageAuditModel.status == "ALERT")
            .order_by(StorageAuditModel.created_at.desc())
            .all()
        )
        return {
            "generated_at": now,
            "expired_products": expired,
            "temperature_alerts": temperature_alerts,
            "damaged_product_count": len({product.id for product in expired}),
        }
