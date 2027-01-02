from typing import Protocol

from app.domain.orders.entities import Order


class OrderRepositoryProtocol(Protocol):
    async def get_by_external_id(self, external_id: int, /) -> Order | None: ...

    async def save(self, entity: Order, /) -> None: ...

    async def update(self, entity: Order, /) -> None: ...
