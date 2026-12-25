from app.core.context import Context
from app.core.protocols import UnitOfWorkProtocol
from app.domain.protocols import POSManagerProtocol
from app.infrastructure.fake_pos.manager import FAKE_POS_DATABASE, FakePOSManager
from app.infrastructure.mongo.uow import MongoUnitOfWork


class FakeContext(Context):
    async def get_pos_manager(self) -> POSManagerProtocol:
        return FakePOSManager(database=self.resource.client[FAKE_POS_DATABASE])


class FakeContextProvider:
    def __call__(self, uow: UnitOfWorkProtocol) -> FakeContext:
        if not isinstance(uow, MongoUnitOfWork):
            raise RuntimeError()

        return FakeContext(uow=uow)
