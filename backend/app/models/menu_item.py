from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from app.db.database import Base


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    name_en = Column(String(150), nullable=False)
    name_local = Column(String(150))
    description = Column(Text)
    price_paise = Column(Integer, nullable=False)
    category = Column(String(50), nullable=False)
    is_veg = Column(Boolean, nullable=False, default=True)
    is_bestseller = Column(Boolean, nullable=False, default=False)
    is_available = Column(Boolean, nullable=False, default=True)
    image_url = Column(String(500))