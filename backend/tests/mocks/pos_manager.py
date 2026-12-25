from pydantic import BaseModel

from app.domain.products.entities import StockEntry
from app.domain.protocols import POSError, POSManagerProtocol


class PosProduct(BaseModel):
    id: str
    stock_quantity: int


class FakePOSManager(POSManagerProtocol):
    def __init__(self) -> None:
        self.products: list[PosProduct] = []
        # True to simulate a POS that does not answer
        self.unavailable = False

    def reset(self) -> None:
        self.unavailable = False
        self.products.clear()

    async def add_stock(self, reason: str, entries: list[StockEntry]) -> None:
        if self.unavailable:
            raise POSError("POS unavailable")

        products = {product.id: product for product in self.products}
        for entry in entries:
            products[entry.pos_id].stock_quantity += entry.quantity

    def add_products(self, products: list[PosProduct]) -> None:
        self.products.extend(products)
