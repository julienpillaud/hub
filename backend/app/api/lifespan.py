from collections.abc import AsyncGenerator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager

from fastapi import FastAPI

from app.core.logger import logger
from app.core.settings import Settings
from app.infrastructure.mongo.resource import MongoResource


def lifespan_factory(
    settings: Settings,
) -> Callable[[FastAPI], AbstractAsyncContextManager[None]]:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        app.state.mongo_resource = await MongoResource.from_settings(settings)
        logger.info("Application startup complete")

        yield

        await app.state.mongo_resource.release()
        logger.info("Application shutdown complete")

    return lifespan
