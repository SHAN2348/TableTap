from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.menu_item import MenuItem

router = APIRouter(prefix="/menu", tags=["menu"])


@router.get("/{restaurant_id}")
def list_available_items(restaurant_id: int, db: Session = Depends(get_db)):
    items = (
        db.query(MenuItem)
        .filter(
            MenuItem.restaurant_id == restaurant_id,
            MenuItem.is_available.is_(True),
        )
        .order_by(MenuItem.category, MenuItem.name_en)
        .all()
    )

    return [
        {
            "id": item.id,
            "name_en": item.name_en,
            "name_local": item.name_local,
            "description": item.description,
            "price_paise": item.price_paise,
            "category": item.category,
            "is_veg": item.is_veg,
            "is_bestseller": item.is_bestseller,
            "image_url": item.image_url,
        }
        for item in items
    ]