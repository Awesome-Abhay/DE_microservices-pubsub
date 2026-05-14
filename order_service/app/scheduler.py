# order_service/app/scheduler.py
# ----------------------------------------------------------------------
# Why this file exists:
# It defines a SCHEDULED background job using APScheduler.
# APScheduler is a small library that lets you say:
#     "run this Python function every X seconds/minutes/hours"
#
# Our job here is a fake "invoice generation" task that runs every minute.
# In a real app this could create PDF invoices, send emails, etc.
# ----------------------------------------------------------------------

from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal
from app.models import ReceivedUserEvent


def generate_invoices_job() -> None:
    """
    The function that runs every minute.
    For now it just prints a log line and counts users we've heard about.
    """
    now = datetime.utcnow().isoformat()

    # Open a DB session, count rows, close it.
    db = SessionLocal()
    try:
        user_count = db.query(ReceivedUserEvent).count()
    finally:
        db.close()

    print(
        f"[scheduler] {now} -> Invoice job ran. "
        f"Users known to Order Service: {user_count}"
    )


def start_scheduler() -> None:
    """Create the scheduler, register the job, and start it."""
    scheduler = BackgroundScheduler()

    # Run generate_invoices_job() every 60 seconds.
    scheduler.add_job(
        generate_invoices_job,
        trigger="interval",
        seconds=60,
        id="invoice_job",
        replace_existing=True,
    )

    scheduler.start()
    print("[scheduler] Started. Invoice job will run every 60 seconds.")
