# order_service/app/redis_subscriber.py
# ----------------------------------------------------------------------
# Why this file exists:
# This is the heart of the Order Service.
# It connects to Redis, subscribes to the 'user_events' channel,
# and waits FOREVER for new messages.
#
# Each time a message arrives, we:
#   1) Parse the JSON
#   2) Print it to the console (so you can see it in docker logs)
#   3) Save it into our own database table
#
# We run this in a BACKGROUND THREAD so it doesn't block FastAPI.
# Threads keep things simple — no asyncio needed.
# ----------------------------------------------------------------------

import json
import threading
import time

import redis

from app.config import settings
from app.database import SessionLocal
from app.models import ReceivedUserEvent


def _handle_message(raw_message: str) -> None:
    """Process ONE message received from Redis."""
    try:
        payload = json.loads(raw_message)         # turn JSON string into dict
    except json.JSONDecodeError:
        print(f"[subscriber] Skipping invalid JSON: {raw_message}")
        return

    event_type = payload.get("event")
    data = payload.get("data", {})

    print(f"[subscriber] Received event '{event_type}' with data: {data}")

    # We only care about user_created events for now.
    if event_type != "user_created":
        return

    # Save the received user info into our own DB.
    db = SessionLocal()
    try:
        new_row = ReceivedUserEvent(
            user_id=data.get("id"),
            name=data.get("name"),
            email=data.get("email"),
        )
        db.add(new_row)
        db.commit()
        print(f"[subscriber] Saved user_id={new_row.user_id} into received_user_events")
    finally:
        db.close()


def _listen_forever() -> None:
    """
    The actual loop. Runs inside a background thread.
    If Redis isn't ready yet (container still starting up), we keep retrying.
    """
    while True:
        try:
            client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
            pubsub = client.pubsub()
            pubsub.subscribe(settings.USER_EVENTS_CHANNEL)
            print(f"[subscriber] Subscribed to channel '{settings.USER_EVENTS_CHANNEL}'")

            # listen() yields every message that arrives on the channel.
            for message in pubsub.listen():
                # The first message is a 'subscribe' confirmation; skip it.
                if message.get("type") != "message":
                    continue
                _handle_message(message["data"])

        except Exception as err:
            # If Redis goes away, wait a bit and reconnect.
            print(f"[subscriber] Connection error: {err}. Retrying in 3s...")
            time.sleep(3)


def start_subscriber_in_background() -> None:
    """Called from main.py on startup. Spawns the listener thread."""
    thread = threading.Thread(target=_listen_forever, daemon=True)
    thread.start()
    print("[subscriber] Background thread started")
