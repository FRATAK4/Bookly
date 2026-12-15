from app.domain.constants import VALIDATION_ERROR_DESCRIPTION_FORMAT
from app.domain.entities.entity import Entity


class DomainError(Exception):
    def __init__(self, description: str) -> None:
        self.description = description
        super().__init__(self.description)


class DomainValidationError(DomainError):
    def __init__(self, errors: list[str]) -> None:
        self.description = VALIDATION_ERROR_DESCRIPTION_FORMAT(errors)
        super().__init__(self.description)


class IncorrectPasswordError(DomainError):
    def __init__(self, password: str) -> None:
        self.description = f"{password} is incorrect"
        super().__init__(self.description)


class EntityAlreadyExistsError(DomainError):
    def __init__(self, entity_type: type[Entity]) -> None:
        self.description = f"This {entity_type.__name__} already exists"
