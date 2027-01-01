from cleanstack import EntityId
from cleanstack.mongo import AsyncMongoRepository, MongoDocument
from pymongo.asynchronous.client_session import AsyncClientSession
from pymongo.asynchronous.database import AsyncDatabase

from app.domain.products.entities import Product
from app.domain.products.repository import ProductRepositoryProtocol


class ProductRepository(ProductRepositoryProtocol):
    domain_entity_type = Product
    collection_name = "products"
    searchable_fields = ()

    def __init__(
        self,
        database: AsyncDatabase[MongoDocument],
        session: AsyncClientSession | None = None,
    ) -> None:
        self.repository = AsyncMongoRepository[Product].from_binding(
            binding=self,
            database=database,
            session=session,
        )

    async def get_by_id(self, entity_id: EntityId, /) -> Product | None:
        return await self.repository.get_by_id(entity_id)

    async def get_by_online_id(self, online_id: str, /) -> Product | None:
        result = await self.repository.collection.find_one(
            {"online_id": online_id},
            session=self.repository.session,
        )
        return self.repository.to_domain_entity(result) if result else None
