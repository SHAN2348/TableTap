import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.restaurant_table import RestaurantTable
from app.models.service_request import ServiceRequest
from app.models.table_session import TableSession
from app.services import service_requests as service_request_service
from app.services import table_session as table_session_service
from app.services.orders import OrderError


@pytest.fixture
def db(tmp_path):
    # A throwaway SQLite database, so these tests never touch Neon.
    engine = create_engine(f"sqlite:///{tmp_path / 'requests.db'}")
    RestaurantTable.__table__.create(bind=engine)
    TableSession.__table__.create(bind=engine)
    ServiceRequest.__table__.create(bind=engine)
    session = sessionmaker(bind=engine)()
    session.add(
        RestaurantTable(
            id=1,
            restaurant_id=1,
            table_number="T1",
            qr_token="qr-token-t1-test",
            pin_hash="unused",
            status="available",
        )
    )
    session.commit()
    yield session
    session.close()


def test_repeated_request_returns_the_open_one(db):
    session_id = table_session_service.get_or_open_session(db, 1)
    first = service_request_service.create_service_request(db, session_id, "water")
    second = service_request_service.create_service_request(db, session_id, "water")
    assert first.id == second.id


def test_different_request_types_are_separate(db):
    session_id = table_session_service.get_or_open_session(db, 1)
    water = service_request_service.create_service_request(db, session_id, "water")
    waiter = service_request_service.create_service_request(db, session_id, "waiter")
    assert water.id != waiter.id


def test_closed_bill_refuses_requests(db):
    session_id = table_session_service.get_or_open_session(db, 1)
    row = db.query(TableSession).filter(TableSession.id == session_id).one()
    row.status = "closed"
    db.commit()
    with pytest.raises(OrderError):
        service_request_service.create_service_request(db, session_id, "water")