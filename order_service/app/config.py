# order_service/app/config.py
# ----------------------------------------------------------------------
# Why this file exists:
# Same idea as user_service/config.py — read settings from env vars.
# We use the SAME database (different table) and the SAME Redis,
# because docker-compose puts them on the same network.
# ----------------------------------------------------------------------

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@postgres:5432/microservices"
    REDIS_URL: str = "redis://redis:6379"

    # Must match the channel name used by User Service's publisher.
    USER_EVENTS_CHANNEL: str = "user_events"


settings = Settings()
