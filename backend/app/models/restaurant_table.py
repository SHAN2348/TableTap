from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint
from app.db.database import Base


class RestaurantTable(Base):
    __tablename__ = "restaurant_tables"
    __table_args__ = (
        UniqueConstraint("restaurant_id", "table_number", name="uq_restaurant_table_number"),
    )

    id = Column(Integer, primary_key=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    table_number = Column(String(20), nullable=False)
    qr_token = Column(String(64), unique=True, nullable=False)
    # The table PIN is stored hashed, never in plain text. See hash_table_pin in app/core/security.py.
    pin_hash = Column(String(255), nullable=False)
    status = Column(String(20), nullable=False, default="available")