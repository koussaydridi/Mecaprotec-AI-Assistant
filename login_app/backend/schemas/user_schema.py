from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    username: str
    password: str
    email: EmailStr
    first_name: str
    phone: str
    role:str


class UserLogin(BaseModel):
    username: str
    password: str

class UserLogout(BaseModel):
    username: str

class UserUpdate(BaseModel):
    nom: str
    email: str
    role: str