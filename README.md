# Currency API

Educational FastAPI project: user registration/login with JWT cookies, and crypto rates from an external API.

## Features
- User registration and login with HTTP Basic auth
- JWT access and refresh cookies
- Profile endpoint
- Crypto currencies and rates from CoinGecko
- Redis cache for external API
- Login rate limit via Redis

## Tech Stack
- FastAPI
- SQLAlchemy (async) + asyncpg
- PostgreSQL
- Redis
- httpx
- PyJWT
- Alembic
- pytest

## Environment Variables
Create `.env` in the project root:
```bash
DB_USER=user
DB_PASSWORD=password
DB_HOST=db
DB_PORT=5432
DB_NAME=Currency

SECRET_KEY=change-me
API_KEY=your-coingecko-key

REDIS_URL=redis://redis:6379/0
```

## Run with Docker
```bash
docker compose up --build
```

The `tests` service runs first. If tests pass, the app starts on:
- http://127.0.0.1:80


## Migrations (Alembic)
Set database URL for Alembic:
```bash
export ALEMBIC_DATABASE_URL="postgresql+asyncpg://$DB_USER:$DB_PASSWORD@$DB_HOST:$DB_PORT/$DB_NAME"
```

Create and apply migrations:
```bash
alembic revision --autogenerate -m "message"
alembic upgrade head
```

## Tests
Tests run automatically when Docker starting

Run all tests in Docker:
```bash
docker compose run --rm tests
```

Run locally:
```bash
pytest -vv -s
```

## API Endpoints
Auth:
- POST `/auth/register`
- GET `/auth/login` (HTTP Basic)
- POST `/auth/refresh`
- GET `/auth/myprofile`

Money:
- GET `/money/currencies`
- GET `/money/rates?symbols=btc,eth&convert_currency=usd`
