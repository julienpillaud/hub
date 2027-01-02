from enum import StrEnum
from typing import Annotated, Any

from pydantic import BaseModel, Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppEnvironment(StrEnum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


class PosMode(StrEnum):
    LIVE = "live"  # Real POS
    FAKE = "fake"  # Simulated POS, stored in the local MongoDB (development only)


class OnlineShopMode(StrEnum):
    LIVE = "live"  # Real online shop
    FAKE = "fake"  # Simulated online shop, stored in the local MongoDB


class DocsConfig(BaseModel):
    docs_url: str | None = None
    redoc_url: str | None = None
    openapi_url: str | None = None
    swagger_ui_parameters: dict[str, Any] | None = {
        "tryItOutEnabled": True,
        "displayRequestDuration": True,
        "persistAuthorization": True,
    }


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore", frozen=True, env_file=".env")

    environment: AppEnvironment
    api_prefix: str = "/api"

    http_client_timeout: int = 10

    mongo_user: str
    mongo_password: str
    mongo_host: str
    mongo_database: str
    mongo_local: bool = False

    pos_mode: PosMode = PosMode.LIVE
    online_shop_mode: OnlineShopMode = OnlineShopMode.LIVE

    wizishop_username: str
    wizishop_password: str
    # Empty: a message without secret would be accepted
    wizishop_webhook_secret: Annotated[str, Field(min_length=1)]

    @computed_field
    @property
    def docs(self) -> dict[str, Any]:
        config = DocsConfig()

        if self.environment == AppEnvironment.DEVELOPMENT:
            return config.model_dump(exclude={"docs_url", "openapi_url"})

        return config.model_dump()

    @computed_field
    @property
    def mongo_uri(self) -> str:
        if self.mongo_local:
            return "mongodb://localhost:27017?replicaSet=rs0"

        pattern = "mongodb+srv://{user}:{password}@{host}"
        return pattern.format(
            user=self.mongo_user,
            password=self.mongo_password,
            host=self.mongo_host,
        )
