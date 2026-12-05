from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, CheckConstraint, func
from app.db.database import Base


class TableSession(Base):
    __tablename__ = "table_sessions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'cash_pending', 'closed')",
            name="ck_table_session_status",
        ),
    )

    id = Column(Integer, primary_key=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    table_id = Column(Integer, ForeignKey("restaurant_tables.id"), nullable=False, index=True)
    status = Column(String(20), nullable=False, default="active")
    started_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    closed_at = Column(DateTime(timezone=True))