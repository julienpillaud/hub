from typing import BinaryIO, Protocol

from app.domain.deliveries.entities import Invoice
from app.domain.orders.entities import OnlineOrder
from app.domain.products.entities import StockEntry
from app.domain.sales.entities import Sale


class POSError(Exception):
    pass


class POSManagerProtocol(Protocol):
    async def add_stock(self, reason: str, entries: list[StockEntry]) -> None: ...

    async def create_sale(self, sale: Sale) -> None: ...


class OnlineShopError(Exception):
    pass


class OnlineShopManagerProtocol(Protocol):
    async def get_order(self, external_id: int) -> OnlineOrder | None: ...


class InvoiceReaderError(Exception):
    pass


class InvoiceReaderProtocol(Protocol):
    async def read(self, document: BinaryIO) -> Invoice: ...
