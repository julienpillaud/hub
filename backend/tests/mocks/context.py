from functools import cached_property

from app.core.context import Context
from app.core.protocols import UnitOfWorkProtocol
from app.domain.protocols import InvoiceReaderProtocol, POSManagerProtocol
from app.infrastructure.mongo.uow import MongoUnitOfWork
from tests.mocks.pos_manager import FakePOSManager
from tests.mocks.reader import FakeInvoiceReader


class MockContext(Context):
    def __init__(
        self,
        uow: MongoUnitOfWork,
        pos_manager: FakePOSManager,
        invoice_reader: FakeInvoiceReader,
    ) -> None:
        super().__init__(uow=uow)
        self._pos_manager = pos_manager
        self._invoice_reader = invoice_reader

    @cached_property
    def invoice_reader(self) -> InvoiceReaderProtocol:
        return self._invoice_reader

    async def get_pos_manager(self) -> POSManagerProtocol:
        return self._pos_manager


class MockContextProvider:
    def __init__(
        self,
        pos_manager: FakePOSManager,
        invoice_reader: FakeInvoiceReader,
    ) -> None:
        self.pos_manager = pos_manager
        self.invoice_reader = invoice_reader

    def __call__(self, uow: UnitOfWorkProtocol) -> MockContext:
        if not isinstance(uow, MongoUnitOfWork):
            raise RuntimeError()

        return MockContext(
            uow=uow,
            pos_manager=self.pos_manager,
            invoice_reader=self.invoice_reader,
        )


class ContextProviderOverride:
    def __init__(self, context_provider: MockContextProvider) -> None:
        self.context_provider = context_provider

    def __call__(self) -> MockContextProvider:
        return self.context_provider
