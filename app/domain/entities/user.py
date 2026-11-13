from __future__ import annotations

import re
from uuid import UUID, uuid4

from app.domain.constants import (
    EMAIL_REGEX,
    PASSWORD_REGEX,
    PHONE_REGEX,
    USER_NAME_REGEX,
)
from app.domain.entities.entity import Entity
from app.domain.error_notification.interfaces import NotifiableExecutor
from app.domain.error_notification.models import Notification
from app.domain.exceptions import IncorrectPasswordError
from app.domain.value_objects.address import Address


class User(Entity, NotifiableExecutor):
    def __init__(
        self,
        id_: UUID,
        email: str,
        phone: str,
        name: str,
        surname: str,
        password: str,
        address: Address,
    ) -> None:
        self._check_email(email)
        self._check_phone(phone)
        self._check_name(name)
        self._check_surname(surname)
        self._check_password(password)
        self.absorb(address)

        self.execute_validation()

        super().__init__(id_)
        self.email = email
        self.phone = phone
        self.name = name
        self.surname = surname
        self.password = password
        self.address = address

    @classmethod
    def register(
        cls,
        email: str,
        phone: str,
        name: str,
        surname: str,
        password: str,
        address: Address,
    ) -> User:
        return cls(uuid4(), email, phone, name, surname, password, address)

    def edit_profile(
        self,
        email: str | None = None,
        phone: str | None = None,
        name: str | None = None,
        surname: str | None = None,
        address: Address | None = None,
    ) -> None:
        if email is not None:
            self._check_email(email)
        if phone is not None:
            self._check_phone(phone)
        if name is not None:
            self._check_name(name)
        if surname is not None:
            self._check_surname(surname)
        if address is not None:
            self.absorb(address)

        self.execute_validation()

        if email is not None:
            self.email = email
        if phone is not None:
            self.phone = phone
        if name is not None:
            self.name = name
        if surname is not None:
            self.surname = surname
        if address is not None:
            self.address = address

    def change_password(self, old: str, new: str) -> None:
        if old != self.password:
            raise IncorrectPasswordError(password=old)
        self._check_password(new)
        self.execute_validation()

        self.password = new

    def _check_email(self, email: str) -> None:
        if not re.fullmatch(EMAIL_REGEX["regex"], email):
            self.add_notification(
                Notification(
                    model="User", field="email", message=f"{EMAIL_REGEX['description']}"
                )
            )

    def _check_phone(self, phone: str) -> None:
        if not re.fullmatch(PHONE_REGEX["regex"], phone):
            self.add_notification(
                Notification(
                    model="User", field="phone", message=f"{PHONE_REGEX['description']}"
                )
            )

    def _check_name(self, name: str) -> None:
        if not re.fullmatch(USER_NAME_REGEX["regex"], name):
            self.add_notification(
                Notification(
                    model="User",
                    field="name",
                    message=f"{USER_NAME_REGEX['description']}",
                )
            )

    def _check_surname(self, name: str) -> None:
        if not re.fullmatch(USER_NAME_REGEX["regex"], name):
            self.add_notification(
                Notification(
                    model="User",
                    field="surname",
                    message=f"{USER_NAME_REGEX['description']}",
                )
            )

    def _check_password(self, password: str) -> None:
        if not re.fullmatch(PASSWORD_REGEX["regex"], password):
            self.add_notification(
                Notification(
                    model="User",
                    field="password",
                    message=f"{PASSWORD_REGEX['description']}",
                )
            )
