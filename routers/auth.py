from fastapi import APIRouter, Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from core.config import ADMIN_REGISTRATION_KEY
from core.database import get_db
from models.user import UserModel
from schemas.user_schema import TokenResponse, UserCreate, UserLogin, UserRead
from services.auth_service import AuthService

router = APIRouter()
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> UserModel:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="يلزم تسجيل الدخول للوصول إلى هذا المورد.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return AuthService.get_user_for_token(db, credentials.credentials)


def require_roles(*roles: str):
    def role_dependency(user: UserModel = Depends(get_current_user)) -> UserModel:
        if user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="ليس لديك صلاحية تنفيذ هذا الإجراء.",
            )
        return user

    return role_dependency


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    x_admin_key: str | None = Header(default=None),
):
    if user_data.role in {"admin", "warehouse"} and (
        not ADMIN_REGISTRATION_KEY
        or x_admin_key is None
        or x_admin_key != ADMIN_REGISTRATION_KEY
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="إنشاء حساب بصلاحيات تشغيلية يتطلب مفتاح الإدارة المضبوط في FRESHSUPPLY_ADMIN_KEY.",
        )
    return AuthService.register(db, user_data)


@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    return {"access_token": AuthService.login(db, credentials)}


@router.get("/me", response_model=UserRead)
def read_me(user: UserModel = Depends(get_current_user)):
    return user
