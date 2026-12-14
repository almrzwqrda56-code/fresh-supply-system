import secrets

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.product import ProductModel
from models.shipment import ShipmentModel
from schemas.shipment_schema import ShipmentCreate

_ALLOWED_TRANSITIONS = {
    "created": {"packed", "cancelled"},
    "packed": {"in_transit", "cancelled"},
    "in_transit": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}


class LogisticService:
    @staticmethod
    def create_shipment(db: Session, shipment_data: ShipmentCreate) -> ShipmentModel:
        product = db.query(ProductModel).filter(ProductModel.id == shipment_data.product_id).first()
        if product is None:
            raise HTTPException(status_code=404, detail="المنتج المطلوب غير موجود.")
        if product.quantity < shipment_data.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="الكمية المطلوبة أكبر من المخزون المتاح.",
            )
        product.quantity -= shipment_data.quantity
        shipment = ShipmentModel(
            tracking_number=f"FS-{secrets.token_hex(5).upper()}",
            product_id=product.id,
            quantity=shipment_data.quantity,
            destination=shipment_data.destination,
            status="created",
        )
        db.add(shipment)
        db.commit()
        db.refresh(shipment)
        return shipment

    @staticmethod
    def track_shipment(db: Session, tracking_number: str) -> ShipmentModel:
        shipment = (
            db.query(ShipmentModel)
            .filter(ShipmentModel.tracking_number == tracking_number)
            .first()
        )
        if shipment is None:
            raise HTTPException(status_code=404, detail="رقم تتبع الشحنة غير موجود.")
        return shipment

    @staticmethod
    def update_status(db: Session, tracking_number: str, new_status: str) -> ShipmentModel:
        shipment = LogisticService.track_shipment(db, tracking_number)
        if new_status not in _ALLOWED_TRANSITIONS[shipment.status]:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"لا يمكن نقل حالة الشحنة من {shipment.status} إلى {new_status}.",
            )
        if new_status == "cancelled":
            product = db.query(ProductModel).filter(ProductModel.id == shipment.product_id).first()
            if product is None:
                raise HTTPException(status_code=404, detail="المنتج المرتبط بالشحنة غير موجود.")
            product.quantity += shipment.quantity
        shipment.status = new_status
        db.commit()
        db.refresh(shipment)
        return shipment
