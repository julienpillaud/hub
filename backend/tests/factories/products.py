import uuid
from typing import Any

from cleanstack.factories.mongo.synchronous import BaseMongoFactory
from cleanstack.mongo import MongoDocument, SyncMongoRepository
from pydantic import BaseModel
from pymongo.synchronous.client_session import ClientSession
from pymongo.synchronous.database import Database

from app.domain.entities import normalize_datetime
from app.domain.products.entities import Product
from tests.factories.fake import faker


class PosProduct(BaseModel):
    id: str
    stock_quantity: int


class ProductRepository:
    domain_entity_type = Product
    collection_name = "products"
    searchable_fields = ()

    def __init__(
        self,
        database: Database[MongoDocument],
        session: ClientSession | None = None,
    ) -> None:
        self.repository = SyncMongoRepository[Product].from_binding(
            binding=self,
            database=database,
            session=session,
        )

    def save(self, entity: Product, /) -> None:
        self.repository.save(entity)


def generate_pos_id() -> str:
    return faker.hexify(text="^" * 24)


def generate_pos_product(**kwargs: Any) -> PosProduct:  # noqa: ANN401
    return PosProduct(
        id=kwargs.get("id", generate_pos_id()),
        stock_quantity=kwargs.get("stock_quantity", faker.random_int(min=0, max=500)),
    )


def generate_product(**kwargs: Any) -> Product:  # noqa: ANN401
    return Product(
        id=uuid.uuid7(),
        pos_id=kwargs.get("pos_id", generate_pos_id()),
        online_id=kwargs.get("online_id"),
        purchase_price=kwargs.get(
            "purchase_price",
            faker.pydecimal(right_digits=4, positive=True, max_value=200),
        ),
        fields=kwargs.get("fields", {}),
        created_at=kwargs.get("created_at", normalize_datetime(faker.date_time())),
        updated_at=kwargs.get("updated_at", normalize_datetime(faker.date_time())),
    )


class ProductFactory(BaseMongoFactory[Product]):
    def build(self, **kwargs: Any) -> Product:  # noqa: ANN401
        return generate_product(**kwargs)

    @property
    def _repository(self) -> ProductRepository:
        return ProductRepository(database=self.database)


class PosProductFactory:
    def __init__(self, database: Database[MongoDocument]) -> None:
        self.database = database

    def create_one(self, **kwargs: Any) -> PosProduct:  # noqa: ANN401
        pos_product = generate_pos_product(**kwargs)
        self.database["pos_products"].insert_one(pos_product.model_dump())
        return pos_product
