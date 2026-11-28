from fastapi import APIRouter, Depends, Form, File, UploadFile
from typing import Annotated, List
from ...services.product_service import get_product_service, ProductService
from ...schemas.product import ProductModel, ProductUpdate, FullProductResponse
from ...services.storage.s3_client import get_s3, S3Client
from ...services.ai.vision_service import get_vision_service, VisionService
from ...services.auth_sevice import get_current_user
from ...schemas.base_response import StatusResonse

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
    product_data: Annotated[ProductModel, Form(...)],
    file: UploadFile = File(...),
    product_service: ProductService = Depends(get_product_service),
    s3_service: S3Client = Depends(get_s3),
    vision_service: VisionService = Depends(get_vision_service)
) -> FullProductResponse:
    pass
    # await file.seek(0)
    # unique_filename = s3_service.generate_photo_name(filename=file.filename)
    # photo_embedding = await vision_service.get_photo_embedding(product_photo=file)
    # await file.seek(0)
    # await s3_service.upload_file()
    # result = await product_service.register(new_data=product_data)
    # return result

@router.patch("/{id}")
async def update_record(
    id: int,
    product_new_data: ProductUpdate,
    product_service: ProductService = Depends(get_product_service)
) -> FullProductResponse:

    result = await product_service.update(id=id,
                                        new_data=product_new_data)
    return result

@router.delete("/{id}")
async def delete_record(
    id: int,
    product_service: ProductService = Depends(get_product_service)
) -> StatusResonse:
    
    await product_service.remove(id=id)
    return StatusResonse(id=id)