from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, CheckConstraint, func
from app.db.database import Base


class ServiceRequest(Base):
    __tablename__ = "service_requests"
    __table_args__ = (
        CheckConstraint(
            "request_type IN ('water', 'cleaning', 'waiter')",
            name="ck_service_request_type",
        ),
        CheckConstraint(
            "status IN ('open', 'resolved')",
            name="ck_service_request_status",
        ),
    )

    id = Column(Integer, primary_key=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    table_id = Column(Integer, ForeignKey("restaurant_tables.id"), nullable=False, index=True)
    request_type = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False, default="open")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    resolved_at = Column(DateTime(timezone=True))