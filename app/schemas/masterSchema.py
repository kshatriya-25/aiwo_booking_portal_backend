# OM VIGHNHARTAYE NAMO NAMAH:
# backend/app/schemas/masterSchema.py

from pydantic import BaseModel, EmailStr
from typing import Optional



class UserBase(BaseModel):
    name: str
    username: str
    email: EmailStr
    phone: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    username: str
    email: EmailStr
    phone: Optional[str] = None


    model_config = {
        "from_attributes": True
    }