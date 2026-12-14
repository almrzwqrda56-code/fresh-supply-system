import datetime

from sqlalchemy import Column, DateTime, Integer, String

from core.database import Base


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, index=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    role = Column(String(20), nullable=False, default="warehouse")
    created_at = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)
