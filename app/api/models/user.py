from pydantic import BaseModel, EmailStr, field_validator, ConfigDict, Field
from fastapi import HTTPException


class UserCreate(BaseModel):
    login: str
    password: str = Field(min_length=5)
    email: EmailStr

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not any(ch.isupper() for ch in v):
            raise HTTPException(
                status_code=400, detail="password must have at least 1 UPPER char"
            )
        if not any(not ch.isalnum() for ch in v):
            raise HTTPException(
                status_code=400, detail="password must have at least 1 special char"
            )
        return v


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    email: EmailStr
