from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.security import hash_password
from app.models.restaurant import Restaurant
from app.services import admin_login

EMAIL = "owner@example.com"


@pytest.fixture
def db(tmp_path):
    # A throwaway SQLite database, so these tests never touch Neon.
    engine = create_engine(f"sqlite:///{tmp_path / 'login.db'}")
    Restaurant.__table__.create(bind=engine)
    session = sessionmaker(bind=engine)()
    session.add(Restaurant(name="Test Cafe", owner_email=EMAIL, password_hash=hash_password("correct-pass")))
    session.commit()
    yield session
    session.close()


def test_correct_password_returns_restaurant_id(db):
    assert admin_login.check_admin_login(db, EMAIL, "correct-pass") == 1


def test_wrong_password_is_rejected(db):
    with pytest.raises(admin_login.AdminLoginFailed):
        admin_login.check_admin_login(db, EMAIL, "wrong-pass")


def test_unknown_email_is_rejected(db):
    with pytest.raises(admin_login.AdminLoginFailed):
        admin_login.check_admin_login(db, "nobody@example.com", "correct-pass")


def test_five_wrong_passwords_lock_the_account_even_for_the_right_one(db):
    for _ in range(admin_login.MAX_FAILED_LOGINS):
        with pytest.raises(admin_login.AdminLoginFailed):
            admin_login.check_admin_login(db, EMAIL, "wrong-pass")
    with pytest.raises(admin_login.AdminLoginFailed):
        admin_login.check_admin_login(db, EMAIL, "correct-pass")


def test_lock_expires_and_the_right_password_works_again(db):
    for _ in range(admin_login.MAX_FAILED_LOGINS):
        with pytest.raises(admin_login.AdminLoginFailed):
            admin_login.check_admin_login(db, EMAIL, "wrong-pass")
    restaurant = db.query(Restaurant).one()
    restaurant.login_locked_until = datetime.now(timezone.utc) - timedelta(minutes=1)
    db.commit()

    assert admin_login.check_admin_login(db, EMAIL, "correct-pass") == 1