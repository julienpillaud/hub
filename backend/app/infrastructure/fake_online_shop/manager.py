from cleanstack.mongo import MongoDocument
from pymongo.asynchronous.database import AsyncDatabase

from app.domain.orders.entities import Order
from app.domain.protocols import OnlineShopError, OnlineShopManagerProtocol


class FakeOnlineShopManager(OnlineShopManagerProtocol):
    def __init__(self, database: AsyncDatabase[MongoDocument]) -> None:
        self.database = database

    async def get_order(self, external_id: int) -> Order:
        order = await self.database["online_orders"].find_one(
            {"external_id": external_id}
        )
        if not order:
            raise OnlineShopError(f"Order {external_id} not found")

        return Order.model_validate(order)
