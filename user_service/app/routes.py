# user_service/app/routes.py
# ----------------------------------------------------------------------
# Why this file exists:
# Holds the actual HTTP endpoints (URL handlers).
# Keeping routes separate from main.py keeps things tidy.
# ----------------------------------------------------------------------

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas import UserCreate, UserResponse
from app.redis_publisher import publish_user_created


# A "router" is just a group of related endpoints.
# We give all endpoints in this file the prefix /users.
router = APIRouter(prefix="/users", tags=["Users"])


# ----------------------------------------------------------------------
# POST /users  ->  create a new user and publish an event
# ----------------------------------------------------------------------
@router.post("/", response_model=UserResponse)
def create_user(user_in: UserCreate, db: Session = Depends(get_db)):
    # 1) Check if a user with this email already exists.
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # 2) Create a new User row from the incoming data.
    new_user = User(name=user_in.name, email=user_in.email)

    # 3) Save it to the database.
    db.add(new_user)
    db.commit()
    db.refresh(new_user)   # reload to get the auto-generated id + created_at

    # 4) Publish a "user_created" event to Redis.
    #    Order Service will pick this up.
    publish_user_created({
        "id": new_user.id,
        "name": new_user.name,
        "email": new_user.email,
    })

    # 5) Return the created user as JSON.
    return new_user


# ----------------------------------------------------------------------
# GET /users  ->  list all users (handy for testing)
# ----------------------------------------------------------------------
@router.get("/", response_model=list[UserResponse])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()
