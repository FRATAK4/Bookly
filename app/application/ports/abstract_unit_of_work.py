from abc import ABC, abstractmethod
from typing import Any, Self

from app.application.ports.entity_repository import EntityRepository
from app.domain.entities.available_date import AvailableDate
from app.domain.entities.business import Business
from app.domain.entities.service import Service
from app.domain.entities.user import User


class AbstractUnitOfWork(ABC):
    _available_dates: EntityRepository[AvailableDate] | None = None
    _businesses: EntityRepository[Business] | None = None
    _services: EntityRepository[Service] | None = None
    _users: EntityRepository[User] | None = None

    @property
    def available_dates(self) -> EntityRepository[AvailableDate]:
        if self._available_dates is None:
            raise ValueError("Cannot use available_dates outside context manager")
        return self._available_dates

    @property
    def businesses(self) -> EntityRepository[Business]:
        if self._businesses is None:
            raise ValueError("Cannot use businesses outside context manager")
        return self._businesses

    @property
    def services(self) -> EntityRepository[Service]:
        if self._services is None:
            raise ValueError("Cannot use services outside context manager")
        return self._services

    @property
    def users(self) -> EntityRepository[User]:
        if self._users is None:
            raise ValueError("Cannot use users outside context manager")
        return self._users

    @abstractmethod
    def commit(self) -> None:
        pass

    @abstractmethod
    def rollback(self) -> None:
        pass

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if exc_val is not None:
            self.rollback()
        self.commit()
