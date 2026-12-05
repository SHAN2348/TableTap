from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, CheckConstraint, UniqueConstraint, func
from app.db.database import Base


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint("amount_paise > 0", name="ck_payment_amount_positive"),
        CheckConstraint("method IN ('online', 'cash')", name="ck_payment_method"),
        CheckConstraint(
            "status IN ('pending', 'completed', 'failed')",
            name="ck_payment_status",
        ),
        UniqueConstraint("gateway_payment_id", name="uq_payment_gateway_id"),
    )

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("table_sessions.id"), nullable=False, index=True)
    amount_paise = Column(Integer, nullable=False)
    method = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False, default="pending")
    gateway_order_id = Column(String(100))
    gateway_payment_id = Column(String(100))
    signature_verified = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)