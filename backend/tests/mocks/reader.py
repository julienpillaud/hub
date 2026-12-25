from typing import BinaryIO

from app.domain.deliveries.entities import Invoice
from app.domain.protocols import InvoiceReaderError, InvoiceReaderProtocol


class FakeInvoiceReader(InvoiceReaderProtocol):
    def __init__(self) -> None:
        # The invoices it can read, any other one is unreadable
        self.invoices: dict[bytes, Invoice] = {}

    def reset(self) -> None:
        self.invoices.clear()

    async def read(self, document: BinaryIO) -> Invoice:
        invoice = self.invoices.get(document.read())
        if invoice is None:
            raise InvoiceReaderError("Unreadable invoice")
        return invoice

    def add_invoice(self, document: bytes, invoice: Invoice) -> None:
        self.invoices[document] = invoice
