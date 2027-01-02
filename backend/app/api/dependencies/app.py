from collections.abc import AsyncIterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from fastapi.requests import Request

from app.core.context import ContextProvider
from app.core.domain import Domain, DomainScope
from app.core.protocols import ContextProviderProtocol, UnitOfWorkProtocol
from app.core.settings import Settings
from app.infrastructure.mongo.uow import MongoUnitOfWork


@lru_cache
def get_settings() -> Settings:
    return Settings()


def get_uow(request: Request) -> MongoUnitOfWork:
    resource = request.app.state.mongo_resource
    return MongoUnitOfWork(resource)


def get_context_provider(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> ContextProviderProtocol:
    return ContextProvider(
        settings=settings,
        http_client=request.app.state.http_client,
    )


class DomainProvider:
    def __init__(self, *, transactional: bool = False) -> None:
        self.transactional = transactional

    async def __call__(
        self,
        uow: Annotated[UnitOfWorkProtocol, Depends(get_uow, use_cache=False)],
        context_provider: Annotated[
            ContextProviderProtocol, Depends(get_context_provider)
        ],
    ) -> AsyncIterator[Domain]:
        async with DomainScope(
            uow=uow,
            context_provider=context_provider,
            transactional=self.transactional,
        ) as domain:
            yield domain


QueryDomain = Annotated[Domain, Depends(DomainProvider(), scope="function")]
CommandDomain = Annotated[
    Domain,
    Depends(DomainProvider(transactional=True), scope="function"),
]
