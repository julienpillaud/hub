from cleanstack.mongo import AsyncMongoRepository, MongoDocument
from pymongo import ASCENDING
from pymongo.asynchronous.client_session import AsyncClientSession
from pymongo.asynchronous.database import AsyncDatabase

from app.domain.deliveries.entities import Delivery, SupplierReference
from app.domain.deliveries.repository import (
    DeliveryRepositoryProtocol,
    SupplierReferenceRepositoryProtocol,
)


class DeliveryRepository(DeliveryRepositoryProtocol):
    domain_entity_type = Delivery
    collection_name = "deliveries"
    searchable_fields = ()

    def __init__(
        self,
        database: AsyncDatabase[MongoDocument],
        session: AsyncClientSession | None = None,
    ) -> None:
        self.repository = AsyncMongoRepository[Delivery].from_binding(
            binding=self,
            database=database,
            session=session,
        )

    async def get_all(self, waiting: bool) -> list[Delivery]:
        query = {}
        if waiting:
            # At least one line without product
            query = {"lines": {"$elemMatch": {"product_id": None}}}

        # Oldest delivery first
        cursor = self.repository.collection.find(
            filter=query,
            sort=[("_id", ASCENDING)],
            session=self.repository.session,
        )
        items = await cursor.to_list()
        return [self.repository.to_domain_entity(item) for item in items]

    async def get_by_invoice_number(
        self,
        supplier: str,
        invoice_number: str,
    ) -> Delivery | None:
        result = await self.repository.collection.find_one(
            {"supplier": supplier, "invoice_number": invoice_number},
            session=self.repository.session,
        )
        return self.repository.to_domain_entity(result) if result else None

    async def save(self, entity: Delivery, /) -> None:
        await self.repository.save(entity)


class SupplierReferenceRepository(SupplierReferenceRepositoryProtocol):
    domain_entity_type = SupplierReference
    collection_name = "supplier_references"
    searchable_fields = ()

    def __init__(
        self,
        database: AsyncDatabase[MongoDocument],
        session: AsyncClientSession | None = None,
    ) -> None:
        self.repository = AsyncMongoRepository[SupplierReference].from_binding(
            binding=self,
            database=database,
            session=session,
        )

    async def get_by_supplier(self, supplier: str, /) -> list[SupplierReference]:
        cursor = self.repository.collection.find(
            filter={"supplier": supplier},
            session=self.repository.session,
        )
        items = await cursor.to_list()
        return [self.repository.to_domain_entity(item) for item in items]
