import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing. Check your .env file.")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Every model class inherits from Base.
# This is how SQLAlchemy knows which classes map to tables.
Base = declarative_base()

from sqlalchemy.orm import sessionmaker

# A factory that creates a new database session on demand.
SessionLocal = sessionmaker(bind=engine, autoflush=False)


def get_db():
    # FastAPI calls this for each request and gives the route a session.
    db = SessionLocal()
    try:
        yield db
    finally:
        # Always close the session, even if the request fails.
        db.close()