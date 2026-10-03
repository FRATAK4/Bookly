from uuid import UUID


class Entity:
    def __init__(self, id_: UUID) -> None:
        self._id = id_

    @property
    def id(self) -> UUID:
        return self._id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, type(self)):
            raise NotImplementedError
        return self.id == other.id

    def __hash__(self) -> int:
        return hash((type(self), self.id))
