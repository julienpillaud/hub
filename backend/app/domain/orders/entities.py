import datetime
import uuid
from collections.abc import Sequence
from enum import StrEnum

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
    discount_amount: DecimalType
    total_amount: DecimalType  # Paid by the customer

    def has_hub_product(self) -> bool:
        return any(line.has_hub_id() for line in self.lines)

    def has_correct_total(self) -> bool:
        amount = self.shipping_amount - self.discount_amount
        for line in self.lines:
            amount += line.quantity * line.price

        return amount == self.total_amount


class OrderStatus(StrEnum):
    TO_SEND = "to_send"  # To the POS
    SOLD = "sold"
    HANDLED = "handled"  # By a person, outside the hub


class OrderFailure(StrEnum):
    ONLINE_SHOP_UNAVAILABLE = "online_shop_unavailable"
    ORDER_NOT_FOUND = "order_not_found"
    WRONG_TOTAL = "wrong_total"
    UNKNOWN_PRODUCTS = "unknown_products"
    POS_UNAVAILABLE = "pos_unavailable"
    UNEXPECTED_ERROR = "unexpected_error"


class Order(BaseEntity):
    external_id: int
    order_number: str
    status: OrderStatus
    received_at: DateTime
    online_order: OnlineOrder | None  # None: not read from the online shop yet
    failure: OrderFailure | None  # Why the order is still to sell
    unknown_products: list[str]  # Online ids of the products missing in the hub
    handled_at: DateTime | None

    @classmethod
    def create(cls, external_id: int, order_number: str) -> Order:
        return cls(
            id=uuid.uuid7(),
            external_id=external_id,
            order_number=order_number,
            status=OrderStatus.TO_SEND,
            received_at=datetime.datetime.now(datetime.UTC),
            online_order=None,
            failure=None,
            unknown_products=[],
            handled_at=None,
        )

    def attach_online_order(self, online_order: OnlineOrder) -> None:
        self.online_order = online_order

    def mark_as_failed(
        self,
        failure: OrderFailure,
        unknown_products: Sequence[str] = (),
    ) -> None:
        self.failure = failure
        self.unknown_products = list(unknown_products)

    def mark_as_sold(self) -> None:
        self.status = OrderStatus.SOLD
        self.failure = None
        self.unknown_products = []

    def set_handled(self, handled: bool) -> None:
        if not handled:
            self.status = OrderStatus.TO_SEND
            self.handled_at = None
            return

        self.status = OrderStatus.HANDLED
        # Keep the first date
        if not self.handled_at:
            self.handled_at = datetime.datetime.now(datetime.UTC)


class OrderUpdate(BaseModel):
    handled: bool
