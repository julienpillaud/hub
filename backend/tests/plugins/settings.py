import pytest

from app.core.settings import AppEnvironment, OnlineShopMode, PosMode, Settings


class SettingsOverride:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def __call__(self) -> Settings:
        return self.settings


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings(
        environment=AppEnvironment.TESTING,
        mongo_user="user",
        mongo_password="password",
        mongo_host="localhost",
        mongo_database="hub_test",
        mongo_local=True,
        pos_mode=PosMode.FAKE,
        online_shop_mode=OnlineShopMode.FAKE,
        wizishop_username="username",
        wizishop_password="password",
        wizishop_webhook_secret="webhook-secret",
    )
