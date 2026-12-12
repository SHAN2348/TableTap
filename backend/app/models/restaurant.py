from sqlalchemy import Column, Integer, String, DateTime, func
from app.db.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    address = Column(String(255))
    owner_email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    # Shared login for kitchen staff. Separate from the owner's password.
    kitchen_password_hash = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

        # Wrong owner-login attempts since the last success or lock.
    failed_login_attempts = Column(Integer, nullable=False, default=0)
    # While this time is in the future, owner login is refused, even with the right password.
    login_locked_until = Column(DateTime(timezone=True), nullable=True)