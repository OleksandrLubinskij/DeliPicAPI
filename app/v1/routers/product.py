from fastapi import APIRouter, Depends, Form, File, UploadFile
from typing import Annotated, List, Optional

from app.schemas.user import UserOut
from ...services.product_service import get_product_service, ProductService
from ...schemas.product import ProductCreate, ProductModel, ProductUpdate, FullProductResponse
from ...services.storage.s3_client import get_s3, S3Client
from ...services.ai.vision_service import get_vision_service, VisionService
from ...services.auth_sevice import get_current_user
from ...schemas.base_response import StatusResonse
from ...services.product_lookup import ProductFacade, get_product_facade

router = APIRouter(
    prefix="/product",
    tags=["Product"],
    dependencies=[Depends(get_current_user)]
)

@router.get("/teapot")
async def product_teapot():
    return {"messsage": "Product is teapot!"}

@router.get("/")
async def read_all_records(
    limit: int = 10,
    offset: int = 0,
    is_accept_state: bool | None = None,
    product_service: ProductService = Depends(get_product_service)
) -> List[FullProductResponse]:
    
    return await product_service.fetch_all(offset=offset,
                                         limit=limit,
                                         is_accept_state=is_accept_state)

@router.get("/{id}")
async def read_record(
    id: int,
    include_embedding: bool = False,
    product_service: ProductService = Depends(get_product_service)
) -> FullProductResponse:
    
        return await product_service.fetch_by_id(id=id,
                                               include_embedding=include_embedding)

@router.post("/")
async def create_record(
    product_data: Annotated[ProductCreate, Form(...)],
    file: UploadFile = File(...),
    product_facade: ProductFacade = Depends(get_product_facade),
    current_user: UserOut = Depends(get_current_user)
) -> FullProductResponse:
    return await product_facade.create_manual(
        product_data=product_data,
        file=file,
        current_user=current_user.id)

@router.patch("/{id}")
async def update_record(
    id: int,
    product_new_data: Annotated[ProductUpdate, Form(...)],
    file: Optional[UploadFile] = File(None),
    product_facade: ProductFacade = Depends(get_product_facade)
) -> FullProductResponse:

    result = await product_facade.update(
         product_id=id,
         new_data=product_new_data,
         file=file)
    return result

@router.delete("/{id}")
async def delete_record(
    id: int,
    product_facade: ProductFacade = Depends(get_product_facade)
) -> StatusResonse:
    
    await product_facade.remove(product_id=id)
    return StatusResonse(id=id)