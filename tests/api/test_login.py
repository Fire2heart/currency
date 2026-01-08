import pytest
from types import SimpleNamespace
from app.core.security import hash_password


@pytest.mark.asyncio
async def test_login_good(fake_users, valid_password, client, override_get_db):
    user_obj = SimpleNamespace(**fake_users[0])
    user_obj.password = hash_password(valid_password)

    override_get_db(user_obj)

    response = await client.get("/auth/login", auth=(user_obj.username, valid_password))

    assert response.status_code == 200
    assert response.json() == {"message": f"Welcome back {user_obj.username}!"}

    assert response.cookies.get("access_token")
    assert response.cookies.get("refresh_token")


@pytest.mark.asyncio
async def test_login_user_not_found(client, override_get_db):

    response = await client.get("/auth/login", auth=("no_user", "anypass"))

    assert response.status_code == 404
    assert response.json() == {"detail": "No such user"}


from types import SimpleNamespace
from app.core.security import hash_password


@pytest.mark.asyncio
async def test_login_wrong_password(
    fake_users, valid_password, client, override_get_db
):
    user_obj = SimpleNamespace(**fake_users[1])
    user_obj.password = hash_password(valid_password)

    override_get_db(user_obj)

    response = await client.get("/auth/login", auth=(user_obj.username, "Wrong!1"))

    assert response.status_code == 401
    assert response.json() == {"detail": "Wrong password"}
    assert response.headers.get("www-authenticate") == "Basic"


@pytest.mark.asyncio
async def test_login_no_auth(client):
    response = await client.get("/auth/login")
    assert response.status_code == 401
