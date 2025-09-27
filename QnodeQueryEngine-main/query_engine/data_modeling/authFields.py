"""
Qiri.ai. Copyright (c) 2024. All rights reserved.
"""
from pydantic import BaseModel

class ApiKey(BaseModel):
    user_id: str
    expires_in_days: int = 90
    never_expires: bool = False

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None

class UserInDB(User):
    hashed_password: str

class Headers(BaseModel):
    Authorization: str
