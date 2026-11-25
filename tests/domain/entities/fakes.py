from uuid import UUID

from app.domain.entities.entity import Entity


class FakeEntity(Entity):
    def __init__(self, id_: UUID, attribute: int) -> None:
        super().__init__(id_)
        self.attribute = attribute


class FakeOtherEntity(Entity):
    pass
