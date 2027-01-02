import datetime
import uuid

from cleanstack import BaseEntity
from pydantic import BaseModel, PositiveInt

from app.domain.entities import DateTime, DecimalType


class OnlineOrderLine(BaseModel):
    online_product_id: str
    name: str
    quantity: PositiveInt
    price: DecimalType

    def has_hub_id(self) -> bool:
        # Our ids are uuids, the other products have a hand-written one
        try:
            uuid.UUID(self.online_product_id)
        except ValueError:
            return False

        return True


class OnlineOrder(BaseModel):
    external_id: int
    order_number: str
    lines: list[OnlineOrderLine]
    shipping_amount: DecimalType
    total_amount: DecimalType  # Paid by the customer

    def has_hub_product(self) -> bool:
        return any(line.has_hub_id() for line in self.lines)

    def has_correct_total(self) -> bool:
        amount = self.shipping_amount
        for line in self.lines:
            amount += line.quantity * line.price

        return amount == self.total_amount


class Order(BaseEntity):
    external_id: int
    order_number: str
    sold: bool  # False: still to sell in the POS
    received_at: DateTime
    online_order: OnlineOrder | None  # None: not read from the online shop yet

    @classmethod
    def create(cls, external_id: int, order_number: str) -> Order:
        return cls(
            id=uuid.uuid7(),
            external_id=external_id,
            order_number=order_number,
            sold=False,
            received_at=datetime.datetime.now(datetime.UTC),
            online_order=None,
        )

    def attach_online_order(self, online_order: OnlineOrder) -> None:
        self.online_order = online_order

    def mark_as_sold(self) -> None:
        self.sold = True
