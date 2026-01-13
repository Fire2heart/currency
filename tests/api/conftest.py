import pytest
import pytest_asyncio

from unittest.mock import AsyncMock, MagicMock

from main import app
from app.core.security import get_current_user
from app.db.database import get_db

import app.api.endpoints.users as users_endpoints


@pytest.fixture
def mock_redis(monkeypatch):
    spam = AsyncMock()
    clear = AsyncMock()
    monkeypatch.setattr(users_endpoints, "spam_check", spam)
    monkeypatch.setattr(users_endpoints, "clear_login_attempts", clear)
    return spam, clear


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
