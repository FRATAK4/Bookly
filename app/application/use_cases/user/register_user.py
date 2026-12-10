from dataclasses import dataclass

from app.application.ports.abstract_unit_of_work import AbstractUnitOfWork


@dataclass
class RegisterUserRequest:
    email: str
    phone: str
    name: str
    surname: str
    password: str
    address_name: str
    address_latitude: float
    address_longitude: float


@dataclass
class RegisterUserResponse:
    email: str


class RegisterUserUseCase:
    def __init__(self, uow: AbstractUnitOfWork) -> None:
        self._uow = uow

    def execute(self, request: RegisterUserRequest) -> RegisterUserResponse:  # type: ignore
        pass
