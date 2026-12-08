# Importing every model here registers every table with SQLAlchemy.
# Any module that imports from app.models gets all tables, so foreign keys always resolve.
from app.models.restaurant import Restaurant  # noqa: F401
from app.models.restaurant_table import RestaurantTable  # noqa: F401
from app.models.menu_item import MenuItem  # noqa: F401
from app.models.table_session import TableSession  # noqa: F401
from app.models.order import Order  # noqa: F401
from app.models.order_item import OrderItem  # noqa: F401
from app.models.service_request import ServiceRequest  # noqa: F401
from app.models.payment import Payment  # noqa: F401