from pydantic import BaseModel, PositiveInt

from app.domain.entities import DecimalType


class OrderLine(BaseModel):
    product_reference: str
    quantity: PositiveInt
    price: DecimalType


class Order(BaseModel):
    external_id: int
    order_number: str
    lines: list[OrderLine]
