from fastapi import APIRouter, FastAPI

from app.api.deliveries.router import router as deliveries_router
from app.api.exceptions import add_exception_handlers
from app.api.lifespan import lifespan_factory
from app.api.orders.router import router as orders_router
from app.core.settings import Settings


def create_fastapi_app(settings: Settings) -> FastAPI:
    app = FastAPI(
        **settings.docs,
        lifespan=lifespan_factory(settings=settings),
    )
    add_exception_handlers(app=app)

    api_router = APIRouter(prefix=settings.api_prefix)
    api_router.include_router(deliveries_router)
    api_router.include_router(orders_router)
    app.include_router(api_router)

    return app
