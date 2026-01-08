# main.py
from app.core.config import app
from app.api.endpoints.users import router as auth_router
from app.api.endpoints.currency import router as money_router

app.include_router(auth_router)
app.include_router(money_router)
