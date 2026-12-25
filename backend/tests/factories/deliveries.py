import uuid
from pathlib import Path
from typing import Any

from cleanstack.factories.mongo.synchronous import BaseMongoFactory
from cleanstack.mongo import MongoDocument, SyncMongoRepository
from pymongo.synchronous.client_session import ClientSession
from pymongo.synchronous.database import Database

from app.domain.deliveries.entities import DeliveryInput, SupplierReference
from tests.factories.fake import faker
from tests.mocks.reader import FakeInvoiceReader

INVOICES_PATH = Path(__file__).resolve().parents[1] / "invoices"


class SupplierReferenceRepository:
    domain_entity_type = SupplierReference
    collection_name = "supplier_references"
    searchable_fields = ()

    def __init__(
        self,
        database: Database[MongoDocument],
        session: ClientSession | None = None,
    ) -> None:
        self.repository = SyncMongoRepository[SupplierReference].from_binding(
            binding=self,
            database=database,
            session=session,
        )

    def save(self, entity: SupplierReference, /) -> None:
        self.repository.save(entity)


def generate_supplier_reference(**kwargs: Any) -> SupplierReference:  # noqa: ANN401
    return SupplierReference(
        id=uuid.uuid7(),
        supplier=kwargs.get("supplier", faker.company()),
        reference=kwargs.get("reference", faker.bothify("REF-####")),
        product_id=kwargs.get("product_id", uuid.uuid7()),
    )


class SupplierReferenceFactory(BaseMongoFactory[SupplierReference]):
    def build(self, **kwargs: Any) -> SupplierReference:  # noqa: ANN401
        return generate_supplier_reference(**kwargs)

    @property
    def _repository(self) -> SupplierReferenceRepository:
        return SupplierReferenceRepository(database=self.database)


class InvoiceFactory:
    def __init__(self, invoice_reader: FakeInvoiceReader) -> None:
        self.invoice_reader = invoice_reader

    def create_one(self, name: str) -> bytes:
        # What must be read in each invoice is next to it (simple.pdf, simple.json)
        path = INVOICES_PATH / name
        document = path.read_bytes()
        expected = path.with_suffix(".json").read_text()
        invoice = DeliveryInput.model_validate_json(expected)
        self.invoice_reader.add_invoice(document=document, invoice=invoice)
        return document
