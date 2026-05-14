# order_service/app/database.py
# ----------------------------------------------------------------------
# Why this file exists:
# Sets up SQLAlchemy connection for the Order Service.
# Almost identical to user_service/database.py — kept separate on
# purpose so each service is self-contained.
# ----------------------------------------------------------------------

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings


engine = create_engine(settings.DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
