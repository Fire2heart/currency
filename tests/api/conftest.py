import pytest
import pytest_asyncio
import httpx

from faker import Faker
from unittest.mock import AsyncMock, MagicMock

from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from main import app
from app.db.database import get_db
from app.core.security import get_current_user


@pytest.fixture(scope="session")
def faker():
    faker = Faker()
    Faker.seed(1234)
    return faker


@pytest.fixture(scope="session")
def fake_users(faker):
    users = []
    for i in range(5):
        users.append(
            {
                "id": i + 1,
                "username": faker.user_name(),
                "password": faker.password(),
                "email": faker.email(),
            }
        )
    return users


@pytest.fixture
def valid_password():
    return "Qwerty!234"


@pytest_asyncio.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture(autouse=True)
def override_get_db():
    result = MagicMock()
    result.scalars.return_value.first.return_value = None

    session = MagicMock()
    session.execute = AsyncMock(return_value=result)
    session.add = MagicMock()
    session.commit = AsyncMock()
    session.refresh = AsyncMock()

    async def _get_db():
        yield session

    app.dependency_overrides[get_db] = _get_db

    def set_user(user):
        result.scalars.return_value.first.return_value = user

    yield set_user
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def override_current_user():
    async def _user():
        return {"id": 1}

    app.dependency_overrides[get_current_user] = _user
    yield
    app.dependency_overrides.pop(get_current_user, None)
