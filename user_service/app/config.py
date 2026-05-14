# user_service/app/config.py
# ----------------------------------------------------------------------
# Why this file exists:
# We don't want to HARDCODE the database URL or Redis URL inside our code.
# Instead, we read them from environment variables (set in docker-compose.yml).
# This keeps secrets out of code and lets us change config without editing files.
# ----------------------------------------------------------------------

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Default values are used if the env variable is not set.
    # Inside Docker, these env variables WILL be set by docker-compose.
    DATABASE_URL: str = "postgresql://postgres:postgres@postgres:5432/microservices"
    REDIS_URL: str = "redis://redis:6379"

    # The Redis "channel" name where we publish user events.
    # Order Service will subscribe to this same channel name.
    USER_EVENTS_CHANNEL: str = "user_events"


# Create ONE settings object that the whole app imports.
settings = Settings()
