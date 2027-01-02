from cleanstack.mongo import MongoDocument
from pymongo.asynchronous.database import AsyncDatabase

from app.domain.orders.entities import OnlineOrder
from app.domain.protocols import OnlineShopManagerProtocol


class FakeOnlineShopManager(OnlineShopManagerProtocol):
    def __init__(self, database: AsyncDatabase[MongoDocument]) -> None:
        self.database = database

    async def get_order(self, external_id: int) -> OnlineOrder | None:
        order = await self.database["online_orders"].find_one(
            {"external_id": external_id}
        )
        return OnlineOrder.model_validate(order) if order else None
