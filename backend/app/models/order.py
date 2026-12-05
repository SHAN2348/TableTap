from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, CheckConstraint, func
from app.db.database import Base


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint(
            "kitchen_status IN ('pending', 'preparing', 'served')",
            name="ck_order_kitchen_status",
        ),
    )

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("table_sessions.id"), nullable=False, index=True)
    is_add_on = Column(Boolean, nullable=False, default=False)
    kitchen_status = Column(String(20), nullable=False, default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)