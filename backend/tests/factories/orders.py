from typing import Any

from cleanstack.mongo import MongoDocument
from pymongo.synchronous.database import Database

from app.domain.orders.entities import OnlineOrder, OnlineOrderLine
from tests.factories.fake import faker


def generate_online_order(**kwargs: Any) -> OnlineOrder:  # noqa: ANN401
    shipping_amount = faker.pydecimal(right_digits=2, positive=True, max_value=20)

    # One line for each online product id
    lines = []
    total_amount = shipping_amount
    for online_product_id in kwargs.get("online_product_ids", [faker.hexify("^" * 32)]):
        line = OnlineOrderLine(
            online_product_id=online_product_id,
            name=faker.word(),
            quantity=faker.random_int(min=1, max=12),
            price=faker.pydecimal(right_digits=2, positive=True, max_value=200),
        )
        lines.append(line)
        total_amount += line.quantity * line.price

    return OnlineOrder(
        external_id=kwargs.get("external_id", faker.random_int(min=1)),
        order_number=kwargs.get("order_number", faker.numerify("00####")),
        lines=lines,
        shipping_amount=shipping_amount,
        total_amount=kwargs.get("total_amount", total_amount),
    )


class OnlineOrderFactory:
    def __init__(self, database: Database[MongoDocument]) -> None:
        self.database = database

    def create_one(self, **kwargs: Any) -> OnlineOrder:  # noqa: ANN401
        online_order = generate_online_order(**kwargs)
        self.database["online_orders"].insert_one(online_order.model_dump())
        return online_order


class WebhookFactory:
    # Same structure as a real message, reduced to the main fields
    def create_one(
        self,
        external_id: int,
        order_number: str,
        status_code: int,
    ) -> dict[str, Any]:
        return {
            "event": {
                "op": "UPDATE",
                "data": {
                    "old": {"status_code": 0},
                    "new": {
                        "id": external_id,
                        "status_code": status_code,
                        "content": {"public_id": order_number, "shippings": []},
                    },
                },
                "type": "order",
            }
        }
