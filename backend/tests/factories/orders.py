import datetime
import uuid
from decimal import Decimal
from typing import Any

from cleanstack.factories.mongo.synchronous import BaseMongoFactory
from cleanstack.mongo import MongoDocument, SyncMongoRepository
from pymongo.synchronous.client_session import ClientSession
from pymongo.synchronous.database import Database

from app.domain.orders.entities import OnlineOrder, OnlineOrderLine, Order, OrderStatus
from tests.factories.fake import faker


def generate_online_order(**kwargs: Any) -> OnlineOrder:  # noqa: ANN401
    shipping_amount = faker.pydecimal(right_digits=2, positive=True, max_value=20)
    discount_amount = kwargs.get("discount_amount", Decimal(0))

    # One line for each online product id
    lines = []
    total_amount = shipping_amount - discount_amount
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
        discount_amount=discount_amount,
        total_amount=kwargs.get("total_amount", total_amount),
    )


class OnlineOrderFactory:
    def __init__(self, database: Database[MongoDocument]) -> None:
        self.database = database

    def create_one(self, **kwargs: Any) -> OnlineOrder:  # noqa: ANN401
        online_order = generate_online_order(**kwargs)
        self.database["online_orders"].insert_one(online_order.model_dump())
        return online_order


class OrderRepository:
    domain_entity_type = Order
    collection_name = "orders"
    searchable_fields = ()

    def __init__(
        self,
        database: Database[MongoDocument],
        session: ClientSession | None = None,
    ) -> None:
        self.repository = SyncMongoRepository[Order].from_binding(
            binding=self,
            database=database,
            session=session,
        )

    def save(self, entity: Order, /) -> None:
        self.repository.save(entity)


def generate_order(**kwargs: Any) -> Order:  # noqa: ANN401
    online_order = generate_online_order(**kwargs)

    return Order(
        id=uuid.uuid7(),
        external_id=online_order.external_id,
        order_number=online_order.order_number,
        status=kwargs.get("status", OrderStatus.TO_SEND),
        received_at=datetime.datetime.now(datetime.UTC),
        online_order=online_order,
        failure=kwargs.get("failure"),
        unknown_products=kwargs.get("unknown_products", []),
        handled_at=kwargs.get("handled_at"),
    )


class OrderFactory(BaseMongoFactory[Order]):
    def build(self, **kwargs: Any) -> Order:  # noqa: ANN401
        return generate_order(**kwargs)

    @property
    def _repository(self) -> OrderRepository:
        return OrderRepository(database=self.database)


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
