from pydantic import BaseModel, PositiveInt

from app.domain.entities import DecimalType


class SaleLine(BaseModel):
    pos_product_id: str
    quantity: PositiveInt
    price: DecimalType


class Sale(BaseModel):
    lines: list[SaleLine]
    shipping_amount: DecimalType
    discount_amount: DecimalType
