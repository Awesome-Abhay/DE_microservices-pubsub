# user_service/app/schemas.py
# ----------------------------------------------------------------------
# Why this file exists:
# Pydantic schemas describe the SHAPE of JSON for requests and responses.
# FastAPI uses them to:
#   - validate incoming JSON automatically
#   - generate Swagger documentation
#   - serialize responses
#
# Note: schemas != models.
#   models.py = how data is stored in DB
#   schemas.py = how data looks over HTTP (API)
# ----------------------------------------------------------------------

from pydantic import BaseModel, EmailStr
from datetime import datetime


# Shape of the JSON the client SENDS when creating a user.
class UserCreate(BaseModel):
    name: str
    email: EmailStr   # EmailStr automatically validates the email format


# Shape of the JSON we SEND BACK to the client.
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    created_at: datetime

    # Tells Pydantic it can read attributes from a SQLAlchemy object,
    # not only from a dict.
    class Config:
        from_attributes = True
