from typing import List
from fastapi import APIRouter, Depends
from app.schemas.user import UserOut
from ...services.diary_service import get_diary_service, DiaryService
from ...schemas.diary import DiaryModel, DiaryUpdate, FullDiaryResponse
from ...schemas.base_response import StatusResonse
from datetime import date 
from ...services.auth_sevice import get_current_user
from ...services.diary_facade import DiaryFacade, get_diary_facade

router = APIRouter(
    prefix="/diary",
    tags=["Diary"],
    dependencies=[Depends(get_current_user)]
)

@router.get("/teapot")
async def diary_teapot():
    return {"messsage": "Diary is teapot!"}

@router.get("/")
async def read_all_records(
    limit: int = 10,
    offset: int = 0,
    diary_service: DiaryService = Depends(get_diary_service)
) -> List[FullDiaryResponse]:
    
    return await diary_service.fetch_all(offset=offset,
                                         limit=limit)

@router.get("/date/{date}")
async def read_all_records_by_date(
    target_date: date,
    current_user: UserOut = Depends(get_current_user),
    diary_service:DiaryService = Depends(get_diary_service)
) -> List[FullDiaryResponse]:
    
    return await diary_service.fetch_all_by_date(
        user_id=current_user.id,
        target_date=target_date
    )

@router.get("/{id}")
async def read_record(
    id: int,
    diary_service: DiaryService = Depends(get_diary_service)
) -> FullDiaryResponse:

        return await diary_service.fetch_by_id(id=id)
 
@router.post("/")
async def create_record(
    diary_data: DiaryModel,
    diary_service: DiaryService = Depends(get_diary_service)
) -> FullDiaryResponse:
    
    result = await diary_service.register(new_data=diary_data)
    return result

@router.patch("/{id}")
async def update_record(
    id: int,
    diary_new_data: DiaryUpdate,
    diary_facade: DiaryFacade = Depends(get_diary_facade)
) -> FullDiaryResponse:
    result = await diary_facade.update_diary_record(
         diary_id=id,
         new_diary_data=diary_new_data)
    return result

@router.delete("/{id}")
async def delete_record(
    id: int,
    diary_service: DiaryService = Depends(get_diary_service)
) -> StatusResonse:
    await diary_service.remove(id=id)
    return StatusResonse(id=id)