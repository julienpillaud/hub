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

    async def get_by_ids(self, entity_ids: list[EntityId], /) -> list[Product]:
        cursor = self.repository.collection.find(
            filter={"_id": {"$in": entity_ids}},
            session=self.repository.session,
        )
        items = await cursor.to_list()
        return [self.repository.to_domain_entity(item) for item in items]
