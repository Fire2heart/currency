import httpx
from app.core.config import API_BASE_URL, API_KEY
from app.redis.redis_tools import cache_data
from fastapi import HTTPException, status


HEADERS = {"x-cg-demo-api-key": API_KEY} if API_KEY else {}


def _raise_upstream_error(exc: httpx.HTTPStatusError) -> None:
    status_app = exc.response.status_code
    if status_app == 429:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit from service",
        )
    if 400 <= status_app < 500:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY, detail="Service rejected request"
        )
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Service error"
    )


async def _request_json(path: str, params: dict | None = None):
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10) as client:
        try:
            resp = await client.get(path, headers=HEADERS, params=params)
            resp.raise_for_status()
            return resp.json()
        except httpx.ConnectError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="No connection"
            ) from exc
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Service unavailable",
            ) from exc
        except httpx.HTTPStatusError as exc:
            _raise_upstream_error(exc)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Upstream returned invalid JSON",
            ) from exc


async def fetch_currencies():
    return await cache_data(
        lambda: _request_json("/simple/supported_vs_currencies"), "currencies"
    )


async def fetch_rate(symbols: str, convert_currency: str):
    params = {
        "vs_currencies": convert_currency,
        "symbols": symbols,
        "include_24hr_change": True,
        "include_last_updated_at": True,
    }

    parts = [s.strip().lower() for s in symbols.split(",") if s.strip()]
    parts.sort()
    convert_norm = (convert_currency or "").lower()
    key = f"rates:{convert_norm}:{','.join(parts)}"

    return await cache_data(lambda: _request_json("/simple/price", params=params), key)
