from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict


# Schema for creating a user
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    role: str = "employee"


# Schema for returning user details
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)