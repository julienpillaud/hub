from cleanstack.mongo import MongoDocument
from pymongo.asynchronous.database import AsyncDatabase

from app.domain.products.entities import StockEntry
from app.domain.protocols import POSError, POSManagerProtocol
from app.domain.sales.entities import Sale


class FakePOSManager(POSManagerProtocol):
    def __init__(self, database: AsyncDatabase[MongoDocument]) -> None:
        self.database = database

    async def add_stock(self, reason: str, entries: list[StockEntry]) -> None:
        for entry in entries:
            result = await self.database["pos_products"].update_one(
                {"id": entry.pos_product_id},
                {"$inc": {"stock_quantity": entry.quantity}},
            )
            if result.matched_count == 0:
                raise POSError(f"Product {entry.pos_product_id} not found")

    async def create_sale(self, sale: Sale) -> None:
        await self.database["pos_sales"].insert_one(sale.model_dump())
