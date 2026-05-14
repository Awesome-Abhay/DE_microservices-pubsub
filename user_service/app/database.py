# user_service/app/database.py
# ----------------------------------------------------------------------
# Why this file exists:
# It sets up the connection to PostgreSQL using SQLAlchemy.
# Every other file (models, routes) imports from here.
#
# Three important things:
#   1) engine     -> the actual connection to the DB
#   2) SessionLocal -> a factory that gives us a "session" (like a DB cursor)
#   3) Base       -> the parent class for all our table models
# ----------------------------------------------------------------------

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings


# 1) The engine knows HOW to talk to the database.
engine = create_engine(settings.DATABASE_URL)

# 2) SessionLocal() will give us a new DB session each time we call it.
#    A session is what we use to add/query rows.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3) Base is the parent class for our models (e.g. User).
#    SQLAlchemy collects all subclasses of Base to know what tables to create.
Base = declarative_base()


# Helper function used by FastAPI routes.
# It opens a DB session, gives it to the route, and closes it after.
def get_db():
    db = SessionLocal()
    try:
        yield db        # hand the session to the route
    finally:
        db.close()      # always close, even if an error happened
