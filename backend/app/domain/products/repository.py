from typing import Protocol

from cleanstack import EntityId

from app.domain.products.entities import Product


class ProductRepositoryProtocol(Protocol):
    async def get_by_id(self, entity_id: EntityId, /) -> Product | None: ...

    async def get_by_online_id(self, online_id: str, /) -> Product | None: ...
