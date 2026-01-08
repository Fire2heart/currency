import pytest
from fastapi import HTTPException

from main import app
import app.api.endpoints.currency as currency_endpoints


@pytest.mark.asyncio
async def test_currencies_unauthorized(client):
    response = await client.get("/money/currencies")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


@pytest.mark.asyncio
async def test_currencies_ok(client, override_current_user, monkeypatch):
    async def fake_fetch_currencies():
        return ["usd", "eur", "btc"]

    monkeypatch.setattr(currency_endpoints, "fetch_currencies", fake_fetch_currencies)

    response = await client.get("/money/currencies")

    assert response.status_code == 200
    assert response.json() == ["usd", "eur", "btc"]


@pytest.mark.asyncio
async def test_currencies_upstream_error(client, override_current_user, monkeypatch):
    async def fake_fetch_currencies():
        raise HTTPException(status_code=503, detail="No connection")

    monkeypatch.setattr(currency_endpoints, "fetch_currencies", fake_fetch_currencies)

    response = await client.get("/money/currencies")

    assert response.status_code == 503
    assert response.json() == {"detail": "No connection"}
