# user_service/app/models.py
# ----------------------------------------------------------------------
# Why this file exists:
# It defines the database TABLES as Python classes.
# SQLAlchemy reads these classes and creates real tables in PostgreSQL.
# ----------------------------------------------------------------------

from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

from app.database import Base


# This class becomes a table named "users" in PostgreSQL.
class User(Base):
    __tablename__ = "users"

    # Auto-incrementing primary key
    id = Column(Integer, primary_key=True, index=True)

    # User's name (required, max length 100)
    name = Column(String(100), nullable=False)

    # User's email (required, must be unique so two users can't share it)
    email = Column(String(150), unique=True, nullable=False, index=True)

    # When the user was created (set automatically)
    created_at = Column(DateTime, default=datetime.utcnow)
