from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from core.database import get_db
from models.user import UserModel
from routers.auth import get_current_user, require_roles
from schemas.shipment_schema import ShipmentCreate, ShipmentRead, ShipmentStatusUpdate
from services.logistic_service import LogisticService

router = APIRouter()


@router.post("", response_model=ShipmentRead, status_code=status.HTTP_201_CREATED)
def create_shipment(
    shipment_data: ShipmentCreate,
    db: Session = Depends(get_db),
    _: UserModel = Depends(require_roles("admin", "warehouse")),
):
    return LogisticService.create_shipment(db, shipment_data)


@router.get("/{tracking_number}", response_model=ShipmentRead)
def track_shipment(
    tracking_number: str,
    db: Session = Depends(get_db),
    _: UserModel = Depends(get_current_user),
):
    return LogisticService.track_shipment(db, tracking_number)


@router.patch("/{tracking_number}/status", response_model=ShipmentRead)
def update_shipment_status(
    tracking_number: str,
    update: ShipmentStatusUpdate,
    db: Session = Depends(get_db),
    _: UserModel = Depends(require_roles("admin", "warehouse")),
):
    return LogisticService.update_status(db, tracking_number, update.status)
