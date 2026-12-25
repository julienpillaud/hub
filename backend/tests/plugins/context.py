from collections.abc import Iterator

import pytest

from tests.mocks.context import MockContextProvider
from tests.mocks.pos_manager import FakePOSManager
from tests.mocks.reader import FakeInvoiceReader


@pytest.fixture(scope="session")
def fake_pos_manager() -> FakePOSManager:
    return FakePOSManager()


@pytest.fixture(autouse=True)
def _reset_fake_pos_manager(fake_pos_manager: FakePOSManager) -> Iterator[None]:
    yield
    fake_pos_manager.reset()


@pytest.fixture(scope="session")
def fake_invoice_reader() -> FakeInvoiceReader:
    return FakeInvoiceReader()


@pytest.fixture(autouse=True)
def _reset_fake_invoice_reader(
    fake_invoice_reader: FakeInvoiceReader,
) -> Iterator[None]:
    yield
    fake_invoice_reader.reset()


@pytest.fixture(scope="session")
def context_provider(
    fake_pos_manager: FakePOSManager,
    fake_invoice_reader: FakeInvoiceReader,
) -> MockContextProvider:
    return MockContextProvider(
        pos_manager=fake_pos_manager,
        invoice_reader=fake_invoice_reader,
    )
