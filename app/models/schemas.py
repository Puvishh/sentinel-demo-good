from pydantic import BaseModel, EmailStr
from typing import Optional

class UserResponse(BaseModel):
    username: str
    email: EmailStr
    full_name: str
    disabled: bool
    role: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
