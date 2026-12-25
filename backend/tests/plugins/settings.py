import pytest

from app.core.settings import AppEnvironment, Settings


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
    )
