# Event-Driven Microservices with Redis Pub/Sub

A beginner-friendly project that demonstrates **two FastAPI microservices** communicating
through **Redis Pub/Sub**, with a scheduled background job using **APScheduler**.

Built as a learning project for understanding:
- Microservices architecture
- Event-driven communication
- Docker & Docker Compose
- Redis Pub/Sub
- Scheduled background jobs

---

## Architecture

```
   ┌─────────────────┐                              ┌──────────────────┐
   │  User Service   │  publish "user_created" ───▶ │      Redis       │
   │  (port 8001)    │                              │  channel:        │
   └────────┬────────┘                              │  user_events     │
            │                                       └────────┬─────────┘
            │ saves user                                     │
            ▼                                                │ delivers msg
       PostgreSQL                                            ▼
                                                  ┌────────────────────┐
                                                  │   Order Service    │
                                                  │   (port 8002)      │
                                                  │                    │
                                                  │  • Subscriber      │
                                                  │  • Saves event     │
                                                  │  • APScheduler job │
                                                  │    every 60 sec    │
                                                  └────────────────────┘
```

**Flow:**
1. Client calls `POST /users` on User Service.
2. User Service saves the user to PostgreSQL.
3. User Service publishes a `user_created` event to Redis.
4. Order Service (subscribed to that channel) receives the event.
5. Order Service stores the received info in its own table.
6. Order Service's scheduled job logs an "invoice generated" line every minute.

---

## Tech Stack

| Tool | Why |
|---|---|
| Python 3.11 | Modern stable version |
| FastAPI | Easy web framework + auto Swagger docs |
| SQLAlchemy | ORM (use Python classes instead of raw SQL) |
| PostgreSQL | Reliable relational database |
| Redis Pub/Sub | Simplest way to do event messaging |
| APScheduler | Easy scheduled background jobs |
| Pydantic | Validates request/response JSON |
| Docker Compose | Run everything with one command |

---

## Project Structure

```
microservices_pubsub/
│
├── docker-compose.yml          # starts all 4 containers
│
├── user_service/               # Microservice #1: creates users
│   ├── app/
│   │   ├── main.py             # FastAPI entry point
│   │   ├── config.py           # env-var settings
│   │   ├── database.py         # SQLAlchemy setup
│   │   ├── models.py           # User table
│   │   ├── schemas.py          # Pydantic shapes
│   │   ├── routes.py           # POST /users, GET /users
│   │   └── redis_publisher.py  # publishes to Redis
│   ├── requirements.txt
│   └── Dockerfile
│
├── order_service/              # Microservice #2: listens & schedules
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py           # ReceivedUserEvent table
│   │   ├── redis_subscriber.py # background thread on Redis
│   │   └── scheduler.py        # APScheduler invoice job
│   ├── requirements.txt
│   └── Dockerfile
│
└── README.md
```

---

## Prerequisites

You only need **Docker Desktop** installed.
No need to install Python, Postgres, or Redis on your machine.

---

## Quick Start

```bash
# 1. Move into the project folder
cd microservices_pubsub

# 2. Build and start all 4 containers (postgres, redis, user_service, order_service)
docker compose up --build
```

That's it. Wait ~30 seconds and visit:

| URL | What it is |
|---|---|
| http://localhost:8001/ | User Service health check |
| http://localhost:8001/docs | **User Service Swagger UI** |
| http://localhost:8002/ | Order Service health check |
| http://localhost:8002/docs | **Order Service Swagger UI** |
| http://localhost:8002/received-events | Events received by Order Service |

---

## How to Test (Swagger)

1. Open **http://localhost:8001/docs**
2. Expand `POST /users/` → click **Try it out**
3. Use this body:
   ```json
   {
     "name": "Alice",
     "email": "alice@example.com"
   }
   ```
4. Click **Execute**. You should get a `200` with the created user.
5. Open **http://localhost:8002/received-events** in another tab.
   You should see Alice listed there — proof that the event traveled
   from User Service → Redis → Order Service.

---

## How to Test (curl)

### Create a user
```bash
curl -X POST http://localhost:8001/users/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Alice","email":"alice@example.com"}'
```

### List all users in User Service
```bash
curl http://localhost:8001/users/
```

### See events received by Order Service
```bash
curl http://localhost:8002/received-events
```

---

## Watching It Work Live

Open two extra terminals:

```bash
# Terminal A — see Order Service logs (subscriber + scheduler)
docker compose logs -f order_service

# Terminal B — peek inside Redis directly
docker exec -it redis_broker redis-cli
> SUBSCRIBE user_events
```

Then create a user via Swagger and you'll see the event appear in BOTH places.

Every 60 seconds, you'll also see this in Order Service logs:
```
[scheduler] 2026-05-14T... -> Invoice job ran. Users known to Order Service: 3
```

---

## Useful Docker Commands

| Command | What it does |
|---|---|
| `docker compose up --build` | build images and start everything |
| `docker compose up -d` | start in background (detached) |
| `docker compose down` | stop & remove all containers |
| `docker compose down -v` | also delete the database volume (fresh start) |
| `docker compose ps` | list running containers |
| `docker compose logs -f user_service` | tail logs for one service |

---

## Inspecting the Database (optional)

```bash
# Open a psql shell inside the postgres container
docker exec -it postgres_db psql -U postgres -d microservices

# Then inside psql:
\dt                             -- list tables
SELECT * FROM users;            -- users created by User Service
SELECT * FROM received_user_events;  -- events stored by Order Service
\q                              -- quit
```

---

## What I Learned Building This

- How **microservices** stay decoupled by communicating via events instead of direct API calls.
- How **Redis Pub/Sub** acts as a real-time message broker.
- How **Docker Compose** lets you run multi-service apps with one command.
- How **APScheduler** runs periodic background jobs without needing Celery/RabbitMQ.
- How **FastAPI + Pydantic + SQLAlchemy** combine into a small, clean backend stack.
