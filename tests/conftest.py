import pytest
import pytest_asyncio
import httpx

from faker import Faker

from main import app


@pytest.fixture(scope="session")
def faker():
    faker = Faker()
    Faker.seed(1234)
    return faker


@pytest.fixture(scope="session")
def fake_users(faker):
    users = []
    for i in range(10):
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
