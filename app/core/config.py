import os
from dotenv import load_dotenv
from fastapi import FastAPI

app = FastAPI()

load_dotenv()

user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
name = os.getenv("DB_NAME")

DATABASE_URL = f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{name}"

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1
REFRESH_TOKEN_EXPIRE_MINUTES = 3
SECRET = os.getenv("SECRET_KEY")

API_KEY = os.getenv("API_KEY")
API_BASE_URL = "https://api.coingecko.com/api/v3"
BASE_CURRENCY_TO_CONVERT = "usd"
