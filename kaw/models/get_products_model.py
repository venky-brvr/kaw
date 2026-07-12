"""/android/store/get_products/ response model."""

# ruff: noqa
from typing import List, Optional

from pydantic import BaseModel, RootModel


class ProductItem(BaseModel):
    item_id: int
    item_count: int
    priority: Optional[int] = None
    tag: Optional[str] = None


class PurchasableProduct(BaseModel):
    product_id: str
    product_type: int
    product_balance: int
    product_points: int
    product_item_list: List[ProductItem]
    balance_priority: Optional[int] = None
    points_priority: Optional[int] = None
    original_balance: Optional[int] = None
    original_points: Optional[int] = None
    original_items: List[ProductItem] = []
    points_tag: Optional[str] = None
    balance_tag: Optional[str] = None
    original_price_tag: Optional[str] = None
    promo_start_time: Optional[int] = None
    promo_end_time: Optional[int] = None
    promo_image_name: Optional[str] = None
    starter_pack: Optional[bool] = None
    recommended_priority: int
    bonus_user_balance: Optional[int] = None
    bonus_user_points: Optional[int] = None
    bonus_user_items: Optional[List[ProductItem]] = None
    bonus_group_balance: Optional[int] = None
    bonus_group_points: Optional[int] = None
    bonus_group_items: Optional[List[ProductItem]] = None
    is_subscription: bool
    name: str
    description: str
    price: int
    subscription_display_details: Optional[str] = None


class GetProductsModel(RootModel[List[PurchasableProduct]]):
    root: List[PurchasableProduct]
