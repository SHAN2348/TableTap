from sqlalchemy.orm import Session

from app.models.menu_item import MenuItem
from app.services.orders import OrderError

# These fields can be left empty (null) only if the database allows it.
NOT_NULLABLE = {"name_en", "price_paise", "category", "is_veg", "is_bestseller", "is_available"}


def _to_dict(item: MenuItem) -> dict:
    return {
        "id": item.id,
        "name_en": item.name_en,
        "name_local": item.name_local,
        "description": item.description,
        "price_paise": item.price_paise,
        "category": item.category,
        "is_veg": item.is_veg,
        "is_bestseller": item.is_bestseller,
        "is_available": item.is_available,
        "image_url": item.image_url,
    }


def list_menu(db: Session, restaurant_id: int) -> list[dict]:
    """Every dish for this restaurant, including sold-out ones."""
    items = (
        db.query(MenuItem)
        .filter(MenuItem.restaurant_id == restaurant_id)
        .order_by(MenuItem.category, MenuItem.name_en)
        .all()
    )
    return [_to_dict(item) for item in items]


def create_item(db: Session, restaurant_id: int, data: dict) -> dict:
    try:
        item = MenuItem(restaurant_id=restaurant_id, **data)
        db.add(item)
        db.commit()
        db.refresh(item)
        return _to_dict(item)
    except Exception:
        db.rollback()
        raise


def update_item(db: Session, restaurant_id: int, item_id: int, changes: dict) -> dict:
    """Change only the fields given. An item from another restaurant counts as not found."""
    try:
        item = (
            db.query(MenuItem)
            .filter(MenuItem.id == item_id, MenuItem.restaurant_id == restaurant_id)
            .one_or_none()
        )
        if item is None:
            raise OrderError("Menu item not found.")

        for field, value in changes.items():
            if value is None and field in NOT_NULLABLE:
                raise OrderError(f"{field} cannot be empty.")
            setattr(item, field, value)

        db.commit()
        db.refresh(item)
        return _to_dict(item)
    except Exception:
        db.rollback()
        raise