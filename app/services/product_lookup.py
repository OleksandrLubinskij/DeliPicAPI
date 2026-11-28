from .product_service import ProductService
from .ai.vision_service import VisionService
from .storage.s3_client import S3Client
from ..schemas.product import ProductNutritionResponse, ProductModel
from fastapi import UploadFile

class ProductFacade():
    def __init__(
            self, 
            product_service: ProductService, 
            vision_service: VisionService, 
            s3_service: S3Client
        ):
        self.product_service = product_service,
        self.vision_service = vision_service
        self.s3_service = s3_service

    async def _upload_and_embed(self, file: UploadFile) -> tuple[str, list[float]]:
        await file.seek(0)
        embedding = await self.vision_service.get_photo_embedding(product_photo=file)

        await file.seek(0)
        photo_bytes = await file.read()
        unique_name = self.s3.generate_photo_name(filename=file.filename)
        await self.s3.upload_file(file_data=photo_bytes, object_name=unique_name)

        photo_url = f"{self.s3.get_public_url()}/{unique_name}"
        return photo_url, embedding
    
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
            product_data: ProductModel,
            file: UploadFile,
            current_user: int
    ):
        photo_url, embedding = await self._upload_and_embed(file = file)
        new_product = ProductModel(
            user_id=current_user,
            **product_data.model_dump(),
            photo_path=photo_url,
            photo_vector=embedding,
            is_accepted=True
        )
        return new_product