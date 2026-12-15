from abc import ABC, abstractmethod
from typing import Any, Self

from app.application.ports.abstract_entity_repository import AbstractEntityRepository
from app.domain.entities.available_date import AvailableDate
from app.domain.entities.business import Business
from app.domain.entities.service import Service
from app.domain.entities.user import User


class AbstractUnitOfWork(ABC):
    _available_dates: AbstractEntityRepository[AvailableDate] | None = None
    _businesses: AbstractEntityRepository[Business] | None = None
    _services: AbstractEntityRepository[Service] | None = None
    _users: AbstractEntityRepository[User] | None = None
    _in_unit: bool = False

    @property
    def available_dates(self) -> AbstractEntityRepository[AvailableDate]:
        if not self._in_unit:
            raise ValueError("Cannot use available_dates outside context manager")
        if self._available_dates is None:
            self._available_dates = self._initialize_available_dates()
        return self._available_dates

    @property
    def businesses(self) -> AbstractEntityRepository[Business]:
        if not self._in_unit:
            raise ValueError("Cannot use businesses outside context manager")
        if self._businesses is None:
            self._businesses = self._initialize_businesses()
        return self._businesses

    @property
    def services(self) -> AbstractEntityRepository[Service]:
        if not self._in_unit:
            raise ValueError("Cannot use services outside context manager")
        if self._services is None:
            self._services = self._initialize_services()
        return self._services

    @property
    def users(self) -> AbstractEntityRepository[User]:
        if not self._in_unit:
            raise ValueError("Cannot use users outside context manager")
        if self._users is None:
            self._users = self._initialize_users()
        return self._users

    @abstractmethod
    def _initialize_available_dates(self) -> AbstractEntityRepository[AvailableDate]:
        pass

    @abstractmethod
    def _initialize_businesses(self) -> AbstractEntityRepository[Business]:
        pass

    @abstractmethod
    def _initialize_services(self) -> AbstractEntityRepository[Service]:
        pass

    @abstractmethod
    def _initialize_users(self) -> AbstractEntityRepository[User]:
        pass

    @abstractmethod
    def commit(self) -> None:
        if not self._in_unit:
            raise ValueError("Cannot use commit outside context manager")

    @abstractmethod
    def rollback(self) -> None:
        if not self._in_unit:
            raise ValueError("Cannot use rollback outside context manager")

    def __enter__(self) -> Self:
        self._in_unit = True
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if exc_val is None:
            self.commit()
        else:
            self.rollback()
        self._in_unit = False
        self._available_dates = None
        self._businesses = None
        self._services = None
        self._users = None
