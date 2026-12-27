from pydantic import BaseModel

class UserCreate(BaseModel):
    full_name: str
    email: str
    password: str
    business_name: str | None = None

class UserLogin(BaseModel):
    email: str
    password: str