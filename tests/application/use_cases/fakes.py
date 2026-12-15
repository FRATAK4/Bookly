import copy
from uuid import UUID

from app.application.ports.abstract_entity_repository import AbstractEntityRepository
from app.application.ports.abstract_unit_of_work import AbstractUnitOfWork
from app.domain.entities.available_date import AvailableDate
from app.domain.entities.business import Business
from app.domain.entities.entity import Entity
from app.domain.entities.service import Service
from app.domain.entities.user import User
from app.domain.exceptions import EntityAlreadyExistsError
from tests.application.use_cases.typed_dicts import FakeDatabaseDict


class FakeEntityRepository[T: Entity](AbstractEntityRepository[T]):
    def __init__(self, session: set[T]):
        self.session = session

    def insert(self, entity: T) -> T:
        if entity in self.session:
            raise EntityAlreadyExistsError(type(entity))
        self.session.add(entity)
        return entity

    def get(self, id_: UUID) -> T | None:
        for entity in self.session:
            if entity.id == id_:
                return entity
        return None

    def update(self, entity: T) -> T | None:
        if entity not in self.session:
            return None
        self.session.remove(entity)
        self.session.add(entity)
        return entity

    def delete(self, id_: UUID) -> None:
        for entity in self.session:
            if entity.id == id_:
                self.session.remove(entity)


class FakeUnitOfWork(AbstractUnitOfWork):
    def __init__(self, db: FakeDatabaseDict) -> None:
        self._db = db

    def _initialize_available_dates(self) -> FakeEntityRepository[AvailableDate]:
        return FakeEntityRepository[AvailableDate](
            copy.deepcopy(self._db["available_dates"])
        )

    def _initialize_businesses(self) -> FakeEntityRepository[Business]:
        return FakeEntityRepository[Business](copy.deepcopy(self._db["businesses"]))

    def _initialize_services(self) -> FakeEntityRepository[Service]:
        return FakeEntityRepository[Service](copy.deepcopy(self._db["services"]))

    def _initialize_users(self) -> FakeEntityRepository[User]:
        return FakeEntityRepository[User](copy.deepcopy(self._db["users"]))

    def commit(self) -> None:
        super().commit()
        if isinstance(self._available_dates, FakeEntityRepository):
            self._db["available_dates"] = self._available_dates.session
        if isinstance(self._businesses, FakeEntityRepository):
            self._db["businesses"] = self._businesses.session
        if isinstance(self._services, FakeEntityRepository):
            self._db["services"] = self._services.session
        if isinstance(self._users, FakeEntityRepository):
            self._db["users"] = self._users.session

    def rollback(self) -> None:
        super().rollback()
        pass
