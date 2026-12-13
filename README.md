# BIS Platform Backend — business-intelligence signals API

A FastAPI service that serves the output of a daily news/regulation crawler to a web UI. The crawler runs separately on a schedule and writes runs, clients and "episodes" (relevant signals per client) to Cosmos DB. This backend reads those results, manages which sources and topics are monitored, and handles user accounts.

## Design

- **Read-only over crawler output.** The backend never starts or queues crawls; it reads Cosmos directly with no result cache, so the UI always shows what the crawler last wrote.
- **Latest *successful* run wins.** Running or failed attempts stay visible in history but never replace the last good result (`/runs/latest`).
- **Tenant-scoped.** Every query is filtered by tenant.
- **Simple, secure auth.** SQLite for accounts only, salted scrypt password hashes, signed bearer tokens valid for 24h, case-insensitive unique emails.

## API (all under `/api/v1`)

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/auth/signup` · `/auth/login` | Create account / sign in |
| GET | `/auth/me` | Current account |
| GET | `/runs` | Scheduled crawler runs, newest first, paginated |
| GET | `/runs/latest` | Latest successfully completed run |
| GET | `/runs/{run_id}` | One run |
| GET | `/clients`, `/episodes` | Current persisted results |
| — | monitoring configuration | Manage monitored sources and topics |

Interactive docs at `/docs`; `/health` for liveness.

## Tech stack

Python 3.12 · FastAPI · Pydantic · Azure Cosmos DB · SQLite · uv

## Layout

```
app/
  routers/       HTTP layer (auth, crawler results, history, monitoring config)
  controllers/   business logic per router
  handlers/      Cosmos and SQLite access
  config/        settings from environment
skills/          agent instructions used while building the crawler
```

## Run locally

```bash
cp .env.example .env   # BIS_PLATFORM_SECRET, BIS_TENANT_ID, Cosmos credentials
uv sync
uv run uvicorn app.main:app --reload
```

## How I built it

I built the first phases of the wider BIS system — scraping, normalization and client-relevance scoring — and then this API layer so the results could be used in a UI. The router → controller → handler split keeps HTTP, logic and storage testable separately.
