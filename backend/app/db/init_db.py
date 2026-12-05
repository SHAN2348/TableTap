from app.db.database import Base, engine

# Importing each model registers its table on Base.
# If a model isn't imported here, its table won't be created.
from app.models.restaurant import Restaurant  # noqa: F401
from app.models.restaurant_table import RestaurantTable  # noqa: F401
from app.models.menu_item import MenuItem  # noqa: F401
from app.models.table_session import TableSession  # noqa: F401
from app.models.order import Order  # noqa: F401
from app.models.order_item import OrderItem  # noqa: F401
from app.models.service_request import ServiceRequest  # noqa: F401
from app.models.payment import Payment  # noqa: F401


def create_tables():
    # Creates any missing tables. Existing tables are left unchanged.
    Base.metadata.create_all(bind=engine)
    print("Database tables are ready.")


if __name__ == "__main__":
    create_tables()