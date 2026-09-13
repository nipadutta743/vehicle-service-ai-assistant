from sqlalchemy import Boolean, Column, Integer, String

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    # Link user with customer
    customer_id = Column(Integer, nullable=True)

    role = Column(String(50), nullable=False, default="customer")
    is_active = Column(Boolean, default=True)