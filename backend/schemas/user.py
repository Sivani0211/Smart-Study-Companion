
from pydantic import BaseModel, EmailStr, ConfigDict


# Student registration request
class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str


# Student login request
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Student response
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)
