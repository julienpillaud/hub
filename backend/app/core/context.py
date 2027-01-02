from functools import cached_property

from app.core.protocols import UnitOfWorkProtocol
from app.core.settings import OnlineShopMode, PosMode, Settings
from app.domain.context import ContextProtocol
from app.domain.deliveries.repository import (
    DeliveryRepositoryProtocol,
    SupplierReferenceRepositoryProtocol,
)
from app.domain.orders.repository import OrderRepositoryProtocol
from app.domain.products.repository import ProductRepositoryProtocol
from app.domain.protocols import (
    InvoiceReaderProtocol,
    OnlineShopManagerProtocol,
    POSManagerProtocol,
)
from app.infrastructure.fake_online_shop.manager import FakeOnlineShopManager
from app.infrastructure.fake_pos.manager import FakePOSManager
from app.infrastructure.fake_reader.reader import FakeInvoiceReader
from app.infrastructure.mongo.repositories.deliveries import (
    DeliveryRepository,
    SupplierReferenceRepository,
)
from app.infrastructure.mongo.repositories.orders import OrderRepository
from app.infrastructure.mongo.repositories.products import ProductRepository
from app.infrastructure.mongo.uow import MongoUnitOfWork


class Context(ContextProtocol):
    def __init__(self, uow: MongoUnitOfWork, settings: Settings) -> None:
        self.settings = settings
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
    def order_repository(self) -> OrderRepositoryProtocol:
        return OrderRepository(database=self.database, session=self.session)

    @cached_property
    def invoice_reader(self) -> InvoiceReaderProtocol:
        # Until the real reader exists
        return FakeInvoiceReader()

    async def get_pos_manager(self) -> POSManagerProtocol:
        if self.settings.pos_mode == PosMode.FAKE:
            return FakePOSManager(database=self.database)

        raise RuntimeError("No real POS yet: use POS_MODE=fake")

    async def get_online_shop_manager(self) -> OnlineShopManagerProtocol:
        if self.settings.online_shop_mode == OnlineShopMode.FAKE:
            return FakeOnlineShopManager(database=self.database)

        raise RuntimeError("No real online shop yet: use ONLINE_SHOP_MODE=fake")


class ContextProvider:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def __call__(self, uow: UnitOfWorkProtocol) -> Context:
        if not isinstance(uow, MongoUnitOfWork):
            raise RuntimeError()

        return Context(uow=uow, settings=self.settings)
