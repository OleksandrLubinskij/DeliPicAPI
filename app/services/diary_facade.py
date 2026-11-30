from fastapi import Depends

from app.schemas.diary import DiaryUpdate, DiaryUpdateModel

from .product_service import ProductService, get_product_service
from .diary_service import DiaryService, get_diary_service
from .utils import calculate_nutrient_for_weight

class DiaryFacade():
    def __init__(
            self, 
            diary_service: DiaryService, 
            product_service: ProductService):
        self.diary_service = diary_service
        self.product_service = product_service
    
    async def update_diary_record(
            self,
            diary_id: int,
            new_diary_data: DiaryUpdate,
        ):
            diary_record = await self.diary_service.fetch_by_id(id=diary_id)

            update_dict = new_diary_data.model_dump(exclude_unset=True)
            
            target_product_id = update_dict.get("product_id", diary_record.product_id)
            target_weight = update_dict.get("weight", diary_record.weight)

            if target_product_id != diary_record.product_id or target_weight != diary_record.weight:
                product = await self.product_service.fetch_by_id(id=target_product_id)
                update_dict["calories_consumed"] = calculate_nutrient_for_weight(
                    weight=target_weight,
                    value_per_100g=product.calories,
                )
                update_dict["proteins_consumed"] = calculate_nutrient_for_weight(
                    weight=target_weight,
                    value_per_100g=product.proteins,
                )
                update_dict["carbohydrates_consumed"] = calculate_nutrient_for_weight(
                    weight=target_weight,
                    value_per_100g=product.carbohydrates,
                )
                update_dict["fats_consumed"] = calculate_nutrient_for_weight(
                    weight=target_weight,
                    value_per_100g=product.fats,
                )
                update_dict["product_name_snapshot"] = product.name
                
            data_to_save = DiaryUpdateModel(**update_dict)

            return await self.diary_service.update(
                id=diary_id,
                new_data=data_to_save,
            )
            
def get_diary_facade(
        diary_service: DiaryService = Depends(get_diary_service),
        product_service: ProductService = Depends(get_product_service)
    ) -> DiaryFacade:
    return DiaryFacade(diary_service=diary_service,
                       product_service=product_service)
    