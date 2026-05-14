# order_service/app/main.py
# ----------------------------------------------------------------------
# Why this file exists:
# Entry point for the Order Service.
# It does THREE things on startup:
#   1) Creates DB tables
#   2) Starts a background thread that subscribes to Redis 'user_events'
#   3) Exposes a small HTTP API so we can SEE what events were received
# ----------------------------------------------------------------------

from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import models                       # noqa: F401  (register models)
from app.redis_subscriber import start_subscriber_in_background
from app.scheduler import start_scheduler


app = FastAPI(title="Order Service")


@app.on_event("startup")
def on_startup():
    # 1) Make sure the table exists in PostgreSQL
    Base.metadata.create_all(bind=engine)

    # 2) Start the Redis subscriber in a background thread.
    #    It will keep listening forever for new user_created events.
    start_subscriber_in_background()

    # 3) Start the APScheduler job (runs every minute).
    start_scheduler()


# Health check
@app.get("/")
def root():
    return {"service": "order_service", "status": "running"}


# Handy endpoint to view all events Order Service has received so far.
@app.get("/received-events")
def list_received_events(db: Session = Depends(get_db)):
    return db.query(models.ReceivedUserEvent).all()
