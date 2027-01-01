from typing import BinaryIO, Protocol

from app.domain.deliveries.entities import Invoice
from app.domain.products.entities import StockEntry
from app.domain.sales.entities import Sale


class POSError(Exception):
    pass


class POSManagerProtocol(Protocol):
    async def add_stock(self, reason: str, entries: list[StockEntry]) -> None: ...

    async def create_sale(self, sale: Sale) -> None: ...


class InvoiceReaderError(Exception):
    pass


class InvoiceReaderProtocol(Protocol):
    async def read(self, document: BinaryIO) -> Invoice: ...
