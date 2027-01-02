from cleanstack import BaseEntity
from pydantic import BaseModel, PositiveInt

from app.domain.entities import DecimalType


class OnlineOrderLine(BaseModel):
    online_product_id: str
    quantity: PositiveInt
    price: DecimalType


class OnlineOrder(BaseModel):
    external_id: int
    order_number: str
    lines: list[OnlineOrderLine]


class Order(BaseEntity):
    external_id: int
    order_number: str
    sold: bool  # False: still to sell in the POS
