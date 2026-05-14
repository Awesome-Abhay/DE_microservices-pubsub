# order_service/app/models.py
# ----------------------------------------------------------------------
# Why this file exists:
# Defines a table 'received_user_events' where we store every user_created
# event we hear on Redis. This is Order Service's OWN copy of the data.
# ----------------------------------------------------------------------

from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

from app.database import Base


class ReceivedUserEvent(Base):
    __tablename__ = "received_user_events"

    # Our own primary key (NOT the user's id)
    id = Column(Integer, primary_key=True, index=True)

    # The id of the user from User Service
    user_id = Column(Integer, nullable=False)

    name = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False)

    # When we received the event
    received_at = Column(DateTime, default=datetime.utcnow)
