from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional
from ..database.db_enums import UserRole, UserGender

class BaseUser(BaseModel):
    login: str
    email: EmailStr
    gender: UserGender
    weight: float
    height: float
    birth_year: int
    physical_activity: int



class UserCreate(BaseUser):
    password: str

class UserUpdate(BaseModel):
    login: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    gender: Optional[UserGender] = None
    weight: Optional[float] = None
    height: Optional[float] = None
    physical_activity: Optional[int] = None

class UserOut(BaseUser):
    id: int
    daily_calorie_norm: int
    daily_proteins_norm: int
    daily_fats_norm: int
    daily_carbohydrates_norm: int
    role: UserRole

    model_config = ConfigDict(from_attributes=True)

class UserFromDB(UserOut):
    hashed_password: str

class UserLogin(BaseModel):
    login: str
    password: str