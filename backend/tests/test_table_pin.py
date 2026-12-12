from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.security import decode_table_token, hash_table_pin
from app.models.restaurant_table import RestaurantTable
from app.services import table_pin


@pytest.fixture
def db(tmp_path):
    # A throwaway SQLite database, so these tests never touch Neon.
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    RestaurantTable.__table__.create(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    session.add(
        RestaurantTable(
            restaurant_id=1,
            table_number="T1",
            qr_token="qr-token-t1-test",
            pin_hash=hash_table_pin("4821"),
            status="available",
        )
    )
    session.commit()
    yield session
    session.close()


def test_pin_is_never_stored_in_plain_text(db):
    table = db.query(RestaurantTable).one()
    assert table.pin_hash != "4821"
    assert "4821" not in table.pin_hash


def test_correct_pin_returns_a_table_token(db):
    token = table_pin.unlock_table(db, "qr-token-t1-test", "4821")
    assert decode_table_token(token) is not None


def test_wrong_pin_is_rejected(db):
    with pytest.raises(table_pin.WrongPin):
        table_pin.unlock_table(db, "qr-token-t1-test", "0000")


def test_unknown_table_is_rejected(db):
    with pytest.raises(table_pin.TableNotFound):
        table_pin.unlock_table(db, "no-such-token-here", "4821")


def test_five_wrong_pins_lock_the_table_even_for_the_right_pin(db):
    for _ in range(table_pin.MAX_FAILED_ATTEMPTS):
        with pytest.raises(table_pin.WrongPin):
            table_pin.unlock_table(db, "qr-token-t1-test", "0000")
    # The table is now locked. The correct PIN is refused too.
    with pytest.raises(table_pin.TableLocked):
        table_pin.unlock_table(db, "qr-token-t1-test", "4821")


def test_lock_expires_and_the_correct_pin_works_again(db):
    for _ in range(table_pin.MAX_FAILED_ATTEMPTS):
        with pytest.raises(table_pin.WrongPin):
            table_pin.unlock_table(db, "qr-token-t1-test", "0000")
    # Pretend the lock ran out a minute ago.
    table = db.query(RestaurantTable).one()
    table.locked_until = datetime.now(timezone.utc) - timedelta(minutes=1)
    db.commit()

    token = table_pin.unlock_table(db, "qr-token-t1-test", "4821")
    assert decode_table_token(token) is not None


def test_a_correct_pin_resets_the_failure_count(db):
    for _ in range(table_pin.MAX_FAILED_ATTEMPTS - 1):
        with pytest.raises(table_pin.WrongPin):
            table_pin.unlock_table(db, "qr-token-t1-test", "0000")
    table_pin.unlock_table(db, "qr-token-t1-test", "4821")
    # The counter started again, so one more wrong PIN doesn't lock the table.
    with pytest.raises(table_pin.WrongPin):
        table_pin.unlock_table(db, "qr-token-t1-test", "0000")
    assert db.query(RestaurantTable).one().locked_until is None