from .product_service import ProductService, get_product_service
from .ai.vision_service import VisionService, get_vision_service
from .storage.s3_client import S3Client, get_s3
from ..schemas.product import ProductCreate, ProductNutritionResponse, ProductModel, ProductUpdate, FullProductResponse, ProductUpdateModel
from fastapi import Depends, UploadFile

class ProductFacade():
    def __init__(
            self, 
            product_service: ProductService, 
            vision_service: VisionService, 
            s3: S3Client
        ):
        self.product_service = product_service
        self.vision_service = vision_service
        self.s3 = s3

    async def _upload_and_embed(self, file: UploadFile) -> tuple[str, list[float]]:
        await file.seek(0)
        embedding = await self.vision_service.get_photo_embedding(product_photo=file)

        await file.seek(0)
        photo_bytes = await file.read()
        unique_name = self.s3.generate_photo_name(filename=file.filename)
        await self.s3.upload_file(file_data=photo_bytes, object_name=unique_name)

        photo_url = f"{self.s3.get_public_url()}/{unique_name}"
        return photo_url, embedding

    def _extract_s3_key(self, photo_path: str) -> str:
        return photo_path.split("/")[-1]
    
    async def recognize_or_create_product(
        self,
        file: UploadFile,
        current_user: int,
    ) -> ProductNutritionResponse:

        await file.seek(0)
        photo_embedding = await self.vision_service.get_photo_embedding(product_photo=file)
        product = await self.product_service.fetch_by_embedding(
            user_id=current_user,
            embedding=photo_embedding)
        if product:
            return product
        else:
            await file.seek(0)
            vision_response = await self.vision_service.define_product(product_photo=file)
            
        await file.seek(0)
        photo_bytes = await file.read()
        
        unique_filename = self.s3.generate_photo_name(filename = file.filename)
        
        await self.s3.upload_file(file_data=photo_bytes,
                                object_name=unique_filename)
        s3_public_url = self.s3.get_public_url()
        new_product = ProductModel(user_id=current_user,
                                    name=vision_response.name,
                                    calories=vision_response.calories,
                                    proteins=vision_response.proteins,
                                    carbohydrates=vision_response.carbohydrates,
                                    fats=vision_response.fats,
                                    photo_path=f"{s3_public_url}/{unique_filename}",
                                    photo_vector=photo_embedding,
                                    is_accepted=False)
                
        new_product_instance = await self.product_service.register(new_data=new_product)
                                        
        return new_product_instance

    async def create_manual(
        self,
        product_data: ProductCreate,
        file: UploadFile | None,
        current_user: int
    ) -> FullProductResponse:
        photo_url = None
        embedding = None

        if file:
            photo_url, embedding = await self._upload_and_embed(file=file)

        new_product = ProductModel(
            user_id=current_user,
            **product_data.model_dump(),
            photo_path=photo_url,
            photo_vector=embedding,
            is_accepted=True
        )
        return await self.product_service.register(new_data=new_product)

    async def update(
        self,
        product_id: int,
        new_data: ProductUpdate,
        file: UploadFile | None = None
    ) -> FullProductResponse:
        old_photo_name = None
        update_payload = ProductUpdateModel(**new_data.model_dump(exclude_unset=True))

        if file:
            existing_product = await self.product_service.fetch_by_id(id=product_id)
            if existing_product and existing_product.photo_path:
                old_photo_name = self._extract_s3_key(existing_product.photo_path)

            photo_url, embedding = await self._upload_and_embed(file=file)
            update_payload.photo_path = photo_url
            update_payload.photo_vector = embedding

        product_instance = await self.product_service.update(
            id=product_id,
            new_data=update_payload
        )

        if old_photo_name:
            await self.s3.delete_file(old_photo_name)

        return product_instance

    async def remove(
            self,
            product_id: int
    ):
        existing_product = await self.product_service.fetch_by_id(id=product_id)
        old_photo_path = self._extract_s3_key(existing_product.photo_path)
        result = await self.product_service.remove(id=product_id)
        if old_photo_path:
            await self.s3.delete_file(old_photo_path)

        return result

def get_product_facade(product_service: ProductService = Depends(get_product_service),
                       s3: S3Client = Depends(get_s3),
                       vision_service: VisionService = Depends(get_vision_service)):
    
    return ProductFacade(product_service=product_service,
                         s3=s3,
                         vision_service=vision_service)