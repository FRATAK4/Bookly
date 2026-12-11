from uuid import UUID

from app.application.ports.entity_repository import EntityRepository
from app.domain.entities.user import User
from app.domain.exceptions import ConflictError

fake_users: set[User] = set()


class FakeUserRepository(EntityRepository[User]):
    def __init__(self, session: set[User]):
        self.session = session

    def insert(self, entity: User) -> User:
        if entity in self.session:
            raise ConflictError(
                description=f"User with email: {entity.email} already exists"
            )
        self.session.add(entity)
        return entity

    def get(self, id_: UUID) -> User | None:
        for user in self.session:
            if user.id == id_:
                return user
        return None

    def update(self, entity: User) -> User | None:
        if entity not in self.session:
            return None
        self.session.remove(entity)
        self.session.add(entity)
        return entity

    def delete(self, id_: UUID) -> None:
        for user in self.session:
            if user.id == id_:
                self.session.remove(user)
