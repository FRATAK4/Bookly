from abc import ABC, abstractmethod
from typing import TypeVar
from uuid import UUID

from app.domain.entities.entity import Entity

T = TypeVar("T")


class EntityRepository[T: Entity](ABC):
    @abstractmethod
    def insert(self, entity: T) -> T:
        pass

    @abstractmethod
    def get(self, id_: UUID) -> T | None:
        pass

    @abstractmethod
    def update(self, entity: T) -> T | None:
        pass

    @abstractmethod
    def delete(self, id_: UUID) -> None:
        pass
