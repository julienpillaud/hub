from cleanstack import EntityId
from cleanstack.mongo import AsyncMongoRepository, MongoDocument
from pymongo import ASCENDING, DESCENDING
from pymongo.asynchronous.client_session import AsyncClientSession
from pymongo.asynchronous.database import AsyncDatabase

from app.domain.orders.entities import Order, OrderStatus
from app.domain.orders.repository import OrderRepositoryProtocol


class OrderRepository(OrderRepositoryProtocol):
    domain_entity_type = Order
    collection_name = "orders"
    searchable_fields = ()

    def __init__(
        self,
        database: AsyncDatabase[MongoDocument],
        session: AsyncClientSession | None = None,
    ) -> None:
        self.repository = AsyncMongoRepository[Order].from_binding(
            binding=self,
            database=database,
            session=session,
        )

    async def get_all(self, status: OrderStatus | None) -> list[Order]:
        query = {}
        if status:
            query = {"status": status}

        # Oldest order first, but last handled first
        sort = [("_id", ASCENDING)]
        if status == OrderStatus.HANDLED:
            sort = [("handled_at", DESCENDING)]

        cursor = self.repository.collection.find(
            filter=query,
            sort=sort,
            session=self.repository.session,
        )
        items = await cursor.to_list()
        return [self.repository.to_domain_entity(item) for item in items]

    async def get_by_id(self, entity_id: EntityId, /) -> Order | None:
        return await self.repository.get_by_id(entity_id)

    async def get_by_external_id(self, external_id: int, /) -> Order | None:
        result = await self.repository.collection.find_one(
            {"external_id": external_id},
            session=self.repository.session,
        )
        return self.repository.to_domain_entity(result) if result else None

    async def save(self, entity: Order, /) -> None:
        await self.repository.save(entity)

    async def update(self, entity: Order, /) -> None:
        await self.repository.update(entity)

    async def remove(self, entity: Order, /) -> None:
        await self.repository.remove(entity)
