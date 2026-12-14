from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from core.database import get_db
from models.product import ProductModel
from models.user import UserModel
from routers.auth import get_current_user, require_roles
from schemas.product_schema import ProductCreate, ProductRead, StorageAuditRead, TemperatureAudit
from services.inventory_service import InventoryService

router = APIRouter()


@router.post("/products", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def register_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    _: UserModel = Depends(require_roles("admin", "warehouse")),
):
    return InventoryService.register_product(db, product_data)


@router.get("/products", response_model=list[ProductRead])
def list_products(
    db: Session = Depends(get_db),
    _: UserModel = Depends(get_current_user),
):
    return db.query(ProductModel).order_by(ProductModel.id).all()


@router.post("/products/{product_id}/temperature-audits", response_model=StorageAuditRead)
def audit_temperature(
    product_id: int,
    reading: TemperatureAudit,
    db: Session = Depends(get_db),
    _: UserModel = Depends(require_roles("admin", "warehouse")),
):
    return InventoryService.audit_storage_conditions(db, product_id, reading.current_temp)


@router.get("/damage-report")
def damage_report(
    db: Session = Depends(get_db),
    _: UserModel = Depends(require_roles("admin", "warehouse")),
):
    return InventoryService.damage_report(db)
