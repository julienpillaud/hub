from cleanstack.mongo import MongoDocument
from pymongo.asynchronous.database import AsyncDatabase

from app.domain.products.entities import StockEntry
from app.domain.protocols import POSError, POSManagerProtocol

FAKE_POS_DATABASE = "hub_fake_pos"


class FakePOSManager(POSManagerProtocol):
    def __init__(self, database: AsyncDatabase[MongoDocument]) -> None:
        self.database = database

    async def add_stock(self, reason: str, entries: list[StockEntry]) -> None:
        for entry in entries:
            result = await self.database["products"].update_one(
                {"id": entry.pos_id},
                {"$inc": {"stock_quantity": entry.quantity}},
            )
            if result.matched_count == 0:
                raise POSError(f"Product {entry.pos_id} not found")
