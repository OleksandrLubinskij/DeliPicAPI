from pydantic import BaseModel, ConfigDict
from typing import Optional, List


class ProductCreate(BaseModel):
    name: str
    calories: float
    proteins: float
    carbohydrates: float
    fats: float

class ProductModel(ProductCreate):
    user_id: int
    photo_path: str | None = None
    photo_vector: List[float] | None = None
    is_accepted: bool = False

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    calories: Optional[float] = None
    proteins: Optional[float] = None
    carbohydrates: Optional[float] = None
    fats: Optional[float] = None
    photo_path: Optional[str] = None
    photo_vector: List[float] | None = None
    is_accepted: bool = True

class ProductNutritionResponse(BaseModel):
    id: int
    name: str
    calories: float
    proteins: float
    carbohydrates: float
    fats: float

    model_config = ConfigDict(from_attributes=True)

class FullProductResponse(BaseModel):
    id: int
    name: str
    calories: float
    proteins: float
    carbohydrates: float
    fats: float
    user_id: int
    photo_path: str
    is_accepted: bool