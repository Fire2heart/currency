import asyncio
import asyncpg
import pytest
import pytest_asyncio
import os

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from alembic import command
from alembic.config import Config

from main import app
import app.db.database as db
from app.core.config import user, password, host, port, name, REDIS_URL
from app.db.database import get_db

from redis.asyncio import Redis
import app.redis.redis_tools as redis_tools


def _build_urls():
    test_db = f"{name}_test"

    test_db_url = f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{test_db}"
    admin_dsn = f"postgresql://{user}:{password}@{host}:{port}/postgres"

    return test_db_url, admin_dsn, test_db


@pytest_asyncio.fixture(autouse=True)
async def redis_client_for_test(monkeypatch):
    client = Redis.from_url(REDIS_URL, decode_responses=True)
    monkeypatch.setattr(redis_tools, "redis_client", client)
    yield
    await client.aclose()


# @pytest_asyncio.fixture(autouse=True)
# async def clear_redis_login_keys():
#     client = Redis.from_url(REDIS_URL, decode_responses=True)
#     yield
#     keys = await client.keys("login:*")
#     if keys:
#         await client.delete(*keys)
#     await client.aclose()


@pytest_asyncio.fixture(scope="session", autouse=True)
async def test_db():
    test_db_url, admin_dsn, test_db_name = _build_urls()
    os.environ["ALEMBIC_DATABASE_URL"] = test_db_url

    conn = await asyncpg.connect(admin_dsn)
    await conn.execute(f'DROP DATABASE IF EXISTS "{test_db_name}" WITH (FORCE)')
    await conn.execute(f'CREATE DATABASE "{test_db_name}"')
    await conn.close()

    def _upgrade():
        cfg = Config("alembic.ini")
        command.upgrade(cfg, "head")

    await asyncio.to_thread(_upgrade)

    yield test_db_url

    conn = await asyncpg.connect(admin_dsn)
    await conn.execute(f'DROP DATABASE IF EXISTS "{test_db_name}" WITH (FORCE)')
    await conn.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine(test_db):
    engine = create_async_engine(test_db, future=True, echo=False)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest.fixture(autouse=True)
def override_get_db(test_engine):
    session_factory = async_sessionmaker(test_engine, expire_on_commit=False)

    async def _get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = _get_db
    yield
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture(autouse=True)
def patch_async_sessionlocal(test_engine):
    original = db.AsyncSessionLocal
    db.AsyncSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False)
    yield
    db.AsyncSessionLocal = original
