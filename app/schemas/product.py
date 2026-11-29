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
    name: str | None = None
    calories: float | None = None
    proteins: float | None = None
    carbohydrates: float | None = None
    fats: float | None = None

class ProductUpdateModel(ProductUpdate):
    photo_path: str | None = None
    photo_vector: list[float] | None = None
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