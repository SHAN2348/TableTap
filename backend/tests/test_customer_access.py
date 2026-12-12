import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.security import create_table_token
from app.db.database import get_db
from app.main import app
from app.models.restaurant_table import RestaurantTable
from app.models.table_session import TableSession
from app.services import table_session as table_session_service

ORDER_BODY = {"items": [{"menu_item_id": 1, "quantity": 1}]}


@pytest.fixture
def make_session(tmp_path):
    # A throwaway SQLite database, so these tests never touch Neon.
    engine = create_engine(f"sqlite:///{tmp_path / 'customer.db'}")
    RestaurantTable.__table__.create(bind=engine)
    TableSession.__table__.create(bind=engine)
    return sessionmaker(bind=engine)


@pytest.fixture
def db(make_session):
    session = make_session()
    session.add_all([
        RestaurantTable(id=1, restaurant_id=1, table_number="T1", qr_token="qr-token-t1-test", pin_hash="unused", status="available"),
        RestaurantTable(id=2, restaurant_id=1, table_number="T2", qr_token="qr-token-t2-test", pin_hash="unused", status="available"),
    ])
    session.commit()
    yield session
    session.close()


@pytest.fixture
def client(make_session):
    def override_get_db():
        session = make_session()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_first_unlock_opens_a_session(db):
    session_id = table_session_service.get_or_open_session(db, 1)
    row = db.query(TableSession).filter(TableSession.id == session_id).one()
    assert row.table_id == 1
    assert row.status == "active"


def test_second_unlock_joins_the_open_session(db):
    first = table_session_service.get_or_open_session(db, 1)
    second = table_session_service.get_or_open_session(db, 1)
    assert first == second


def test_cash_pending_session_blocks_new_unlocks(db):
    session_id = table_session_service.get_or_open_session(db, 1)
    row = db.query(TableSession).filter(TableSession.id == session_id).one()
    row.status = "cash_pending"
    db.commit()
    with pytest.raises(table_session_service.SessionBlocked):
        table_session_service.get_or_open_session(db, 1)


def test_ordering_without_a_table_token_is_refused(db, client):
    session_id = table_session_service.get_or_open_session(db, 1)
    response = client.post(f"/api/sessions/{session_id}/orders", json=ORDER_BODY)
    assert response.status_code == 401


def test_a_token_for_another_table_is_refused(db, client):
    session_id = table_session_service.get_or_open_session(db, 1)
    token = create_table_token(2)
    response = client.get(
        f"/api/sessions/{session_id}/bill",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 403


def test_me_returns_table_and_open_session(db, client):
    session_id = table_session_service.get_or_open_session(db, 1)
    token = create_table_token(1)
    response = client.get("/api/tables/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    body = response.json()
    assert body["table_number"] == "T1"
    assert body["restaurant_id"] == 1
    assert body["session_id"] == session_id