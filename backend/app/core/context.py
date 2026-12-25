from functools import cached_property

from app.core.protocols import UnitOfWorkProtocol
from app.domain.context import ContextProtocol
from app.domain.deliveries.repository import (
    DeliveryRepositoryProtocol,
    SupplierReferenceRepositoryProtocol,
)
from app.domain.products.repository import ProductRepositoryProtocol
from app.domain.protocols import InvoiceReaderProtocol, POSManagerProtocol
from app.infrastructure.mongo.repositories.deliveries import (
    DeliveryRepository,
    SupplierReferenceRepository,
)
from app.infrastructure.mongo.repositories.products import ProductRepository
from app.infrastructure.mongo.uow import MongoUnitOfWork


class Context(ContextProtocol):
    def __init__(self, uow: MongoUnitOfWork) -> None:
        self.resource = uow.resource
        self.database = uow.resource.database
        self.session = uow.session

    @cached_property
    def product_repository(self) -> ProductRepositoryProtocol:
        return ProductRepository(database=self.database, session=self.session)

    @cached_property
    def delivery_repository(self) -> DeliveryRepositoryProtocol:
        return DeliveryRepository(database=self.database, session=self.session)

    @cached_property
    def supplier_reference_repository(self) -> SupplierReferenceRepositoryProtocol:
        return SupplierReferenceRepository(database=self.database, session=self.session)

    @cached_property
    def invoice_reader(self) -> InvoiceReaderProtocol:
        raise RuntimeError("No invoice reader yet")

    async def get_pos_manager(self) -> POSManagerProtocol:
        raise RuntimeError("No real POS yet: use POS_MODE=fake")


class ContextProvider:
    def __call__(self, uow: UnitOfWorkProtocol) -> Context:
        if not isinstance(uow, MongoUnitOfWork):
            raise RuntimeError()

        return Context(uow=uow)
