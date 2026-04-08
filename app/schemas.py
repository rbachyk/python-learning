from pydantic import BaseModel, EmailStr, constr
from typing import Optional

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    city: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    city: str

class DeleteUserResponse(BaseModel):
    message: str