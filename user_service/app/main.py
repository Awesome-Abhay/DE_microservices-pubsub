# user_service/app/main.py
# ----------------------------------------------------------------------
# Why this file exists:
# This is the ENTRY POINT of the User Service.
# Uvicorn runs this file to start the FastAPI app.
#
# What it does:
#   1) Creates the FastAPI app
#   2) Creates DB tables on startup (so we don't need migrations in this learning project)
#   3) Includes the /users routes
# ----------------------------------------------------------------------

from fastapi import FastAPI

from app.database import Base, engine
from app import models           # noqa: F401  (import so SQLAlchemy sees the User model)
from app.routes import router as users_router


# Create the FastAPI application
app = FastAPI(title="User Service")


# On startup: create any missing tables in the database.
# In real production you would use Alembic migrations, but for learning
# this one-liner is much simpler.
@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)


# Health check endpoint
@app.get("/")
def root():
    return {"service": "user_service", "status": "running"}


# Plug in the /users endpoints defined in routes.py
app.include_router(users_router)
