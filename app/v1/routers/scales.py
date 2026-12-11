from fastapi import APIRouter, Body, Depends, UploadFile, File
import io
from ...schemas.user import UserOut
from ...services.diary_service import DiaryService, get_diary_service
from ...schemas.product import ProductNutritionResponse
from ...schemas.diary import SaveToDiaryRequest, DiaryModel
from ...services.product_lookup import get_product_facade, ProductFacade
from ...services.auth_sevice import get_current_user
from starlette.datastructures import Headers

router = APIRouter(
    prefix="/scales",
    tags=["Scales"],
    dependencies=[Depends(get_current_user)]
)

@router.get("/teapot")
async def scale_teapot():
    return {"messsage": "Scale is teapot!"}

@router.post("/identify_product")
async def identify_product(
    current_user: UserOut = Depends(get_current_user),
    file_bytes: bytes = Body(..., media_type="image/jpeg"),
    product_facade: ProductFacade = Depends(get_product_facade)
    ) -> ProductNutritionResponse:

    file = UploadFile(
        file=io.BytesIO(file_bytes),
        filename="product.jpg",
        headers=Headers({"content-type": "image/jpeg"})
    )
    return await product_facade.recognize_or_create_product(
        file=file,
        current_user=current_user.id)


@router.post("/save_to_diary") 
async def save_to_diary(
    payload: SaveToDiaryRequest,
    current_user: UserOut = Depends(get_current_user),
    diary_service: DiaryService = Depends(get_diary_service)
):
    new_diary_record = DiaryModel(
        user_id=current_user.id,
        product_name_snapshot=payload.product_name,
        product_id=payload.product_id,
        weight=payload.weight,
        calories_consumed=payload.calories,
        proteins_consumed=payload.proteins,
        carbohydrates_consumed=payload.carbohydrates,
        fats_consumed=payload.fats,
        meal_type=payload.meal_type
    )
    await diary_service.register(new_data=new_diary_record)
    return {"message": "Запис успішно збережено"}