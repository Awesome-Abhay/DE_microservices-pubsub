# user_service/app/redis_publisher.py
# ----------------------------------------------------------------------
# Why this file exists:
# A tiny helper to PUBLISH messages to Redis.
# We keep this in its own file so routes.py stays clean.
#
# How Redis Pub/Sub works (recap):
#   - We connect to Redis
#   - We call redis.publish(channel_name, message)
#   - Anyone subscribed to that channel will receive the message
# ----------------------------------------------------------------------

import json
import redis

from app.config import settings


# Connect to Redis ONCE when this module is imported.
# decode_responses=True means Redis returns strings instead of raw bytes.
redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)


def publish_user_created(user_data: dict) -> None:
    """
    Publish a 'user_created' event to Redis.
    user_data is a normal Python dict like:
        {"id": 1, "name": "Alice", "email": "alice@x.com"}
    We convert it to JSON because Redis only sends strings.
    """
    message = json.dumps({
        "event": "user_created",
        "data": user_data,
    })

    # Send the message to the channel.
    # Order Service (in Phase 4) will be listening on this same channel.
    redis_client.publish(settings.USER_EVENTS_CHANNEL, message)
