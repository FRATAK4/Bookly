from __future__ import annotations

import re
from uuid import UUID, uuid4

from app.domain.constants import (
    BUSINESS_TYPES,
    DESCRIPTION_REGEX,
    EMAIL_REGEX,
    MAX_SERVICE_COUNT,
    NAME_REGEX,
)
from app.domain.entities.entity import Entity
from app.domain.error_notification.interfaces import NotifiableExecutor
from app.domain.error_notification.models import Notification
from app.domain.value_objects.address import Address


class Business(Entity, NotifiableExecutor):
    def __init__(
        self,
        id_: UUID,
        name: str,
        description: str,
        address: Address,
        business_type: str,
        service_count: int,
        owners_email: str,
    ) -> None:
        self._check_name(name)
        self._check_description(description)
        self.absorb(address)
        self._check_business_type(business_type)
        self._check_service_count(service_count)
        self._check_owners_email(owners_email)

        self.execute_validation()

        super().__init__(id_)
        self.name = name
        self.description = description
        self.address = address
        self.business_type = business_type
        self.service_count = service_count
        self.owners_email = owners_email

    @classmethod
    def register(
        cls,
        name: str,
        description: str,
        address: Address,
        business_type: str,
        owners_email: str,
    ) -> Business:
        return cls(uuid4(), name, description, address, business_type, 0, owners_email)

    def edit(
        self,
        name: str | None = None,
        description: str | None = None,
        address: Address | None = None,
        business_type: str | None = None,
    ) -> None:
        if name is not None:
            self._check_name(name)
        if description is not None:
            self._check_description(description)
        if address is not None:
            self.absorb(address)
        if business_type is not None:
            self._check_business_type(business_type)

        self.execute_validation()

        if name is not None:
            self.name = name
        if description is not None:
            self.description = description
        if address is not None:
            self.address = address
        if business_type is not None:
            self.business_type = business_type

    def increase_service_count(self) -> None:
        self._check_service_count(self.service_count + 1)
        self.execute_validation()
        self.service_count += 1

    def _check_name(self, name: str) -> None:
        if not re.fullmatch(NAME_REGEX["regex"], name):
            self.add_notification(
                Notification(
                    model="Business",
                    field="name",
                    message=f"{NAME_REGEX['description']}",
                )
            )

    def _check_description(self, description: str) -> None:
        if not re.fullmatch(DESCRIPTION_REGEX["regex"], description):
            self.add_notification(
                Notification(
                    model="Business",
                    field="description",
                    message=f"{DESCRIPTION_REGEX['description']}",
                )
            )

    def _check_business_type(self, business_type: str) -> None:
        if business_type not in BUSINESS_TYPES:
            self.add_notification(
                Notification(
                    model="Business",
                    field="business type",
                    message=f"{business_type} is not one of {BUSINESS_TYPES}",
                )
            )

    def _check_service_count(self, service_count: int) -> None:
        if service_count > MAX_SERVICE_COUNT or service_count < 0:
            self.add_notification(
                Notification(
                    model="Business",
                    field="service count",
                    message=f"number of services not in <0, {MAX_SERVICE_COUNT}> range",
                )
            )

    def _check_owners_email(self, owners_email: str) -> None:
        if not re.fullmatch(EMAIL_REGEX["regex"], owners_email):
            self.add_notification(
                Notification(
                    model="Business",
                    field="owners email",
                    message=f"{EMAIL_REGEX['description']}",
                )
            )
