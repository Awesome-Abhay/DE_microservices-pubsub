# Dockerfile  ->  recipe to build the User Service container image
# Each line is a step Docker runs while building the image.

# 1) Start from a small official Python image
FROM python:3.11-slim

# 2) Set the working directory INSIDE the container
WORKDIR /app

# 3) Copy requirements first (so Docker caches dependency installs)
COPY requirements.txt .

# 4) Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5) Copy the rest of the app code into the container
COPY ./app ./app

# 6) Tell Docker which port the app uses inside the container
EXPOSE 8000

# 7) The command that runs when the container starts.
#    Uvicorn serves our FastAPI app from app/main.py
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
