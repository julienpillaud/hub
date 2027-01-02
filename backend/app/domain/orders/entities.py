import uuid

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

    @classmethod
    def create(cls, external_id: int, order_number: str) -> Order:
        return cls(
            id=uuid.uuid7(),
            external_id=external_id,
            order_number=order_number,
            sold=False,
        )

    def mark_as_sold(self) -> None:
        self.sold = True
