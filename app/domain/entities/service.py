from __future__ import annotations

import re
from datetime import timedelta
from uuid import UUID, uuid4

from app.domain.constants import MAX_IN_ADVANCE_TIME, MIN_IN_ADVANCE_TIME, NAME_REGEX
from app.domain.entities.entity import Entity
from app.domain.error_notification.interfaces import NotifiableExecutor
from app.domain.error_notification.models import Notification
from app.domain.value_objects.availability import Availability
from app.domain.value_objects.price import Price


class Service(Entity, NotifiableExecutor):
    def __init__(
        self,
        id_: UUID,
        name: str,
        price: Price,
        availability: Availability,
        in_advance_reservation_time: timedelta,
        business_id: UUID,
    ) -> None:
        self._check_name(name)
        self.absorb(price)
        self.absorb(availability)
        self._check_in_advance_reservation_time(in_advance_reservation_time)

        self.execute_validation()

        super().__init__(id_)
        self.name = name
        self.price = price
        self.availability = availability
        self.in_advance_reservation_time = in_advance_reservation_time
        self.business_id = business_id

    @classmethod
    def register(
        cls,
        name: str,
        price: Price,
        availability: Availability,
        in_advance_reservation_time: timedelta,
        business_id: UUID,
    ) -> Service:
        return cls(
            uuid4(), name, price, availability, in_advance_reservation_time, business_id
        )

    def _check_name(self, name: str) -> None:
        if not re.fullmatch(NAME_REGEX["regex"], name):
            self.add_notification(
                Notification(
                    model="Service",
                    field="name",
                    message=f"{NAME_REGEX['description']}",
                )
            )

    def _check_in_advance_reservation_time(
        self, in_advance_reservation_time: timedelta
    ) -> None:
        if (
            not MIN_IN_ADVANCE_TIME
            <= in_advance_reservation_time
            <= MAX_IN_ADVANCE_TIME
        ):
            self.add_notification(
                Notification(
                    model="Service",
                    field="in advance reservation time",
                    message=f"{in_advance_reservation_time} is out of <{MIN_IN_ADVANCE_TIME}, {MAX_IN_ADVANCE_TIME} range>",
                )
            )
