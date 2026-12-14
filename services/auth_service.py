import hashlib
import hmac
import secrets

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.user import UserModel
from schemas.user_schema import UserCreate, UserLogin

_ITERATIONS = 310_000
_active_tokens: dict[str, int] = {}


def _hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"


def _verify_password(password: str, encoded_hash: str) -> bool:
    salt_hex, expected = encoded_hash.split("$", maxsplit=1)
    actual = _hash_password(password, bytes.fromhex(salt_hex)).split("$", maxsplit=1)[1]
    return hmac.compare_digest(actual, expected)


class AuthService:
    @staticmethod
    def register(db: Session, user_data: UserCreate) -> UserModel:
        if db.query(UserModel).filter(UserModel.username == user_data.username).first():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="اسم المستخدم مسجل مسبقًا.",
            )
        user = UserModel(
            username=user_data.username,
            password_hash=_hash_password(user_data.password),
            role=user_data.role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def login(db: Session, credentials: UserLogin) -> str:
        user = db.query(UserModel).filter(UserModel.username == credentials.username).first()
        if user is None or not _verify_password(credentials.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="اسم المستخدم أو كلمة المرور غير صحيحة.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        token = secrets.token_urlsafe(32)
        _active_tokens[token] = user.id
        return token

    @staticmethod
    def get_user_for_token(db: Session, token: str) -> UserModel:
        user_id = _active_tokens.get(token)
        user = db.query(UserModel).filter(UserModel.id == user_id).first() if user_id else None
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="رمز الدخول غير صالح أو انتهت صلاحيته.",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user
