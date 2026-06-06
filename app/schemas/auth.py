from pydantic import BaseModel, Field, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    email: EmailStr = Field(..., description="User email address")


class UserRegister(UserBase):
    password: str = Field(..., min_length=6, description="Password (minimum 6 characters)")


class UserLogin(UserBase):
    password: str = Field(..., description="Password")


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
