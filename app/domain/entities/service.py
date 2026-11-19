from __future__ import annotations

import re
from datetime import datetime, timedelta
from uuid import UUID, uuid4

from app.domain.constants import MAX_IN_ADVANCE_TIME, MIN_IN_ADVANCE_TIME, NAME_REGEX
from app.domain.entities.available_date import AvailableDate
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

    def edit(self, name: str | None = None, price: Price | None = None) -> None:
        if name is not None:
            self._check_name(name)
        if price is not None:
            self.absorb(price)

        self.execute_validation()

        if name is not None:
            self.name = name
        if price is not None:
            self.price = price

    def initialize_available_dates(self) -> list[AvailableDate]:
        available_dates = []

        now = datetime.now()
        today = True
        current_date = datetime(
            now.year, now.month, now.day, now.hour, (now.minute // 15) * 15
        ) + timedelta(minutes=15)
        end_date = current_date + self.in_advance_reservation_time
        while current_date <= end_date:
            for quarter_of_hour, slots_number in self.availability.get_by_day_number(
                current_date.weekday()
            ).items():
                if today and timedelta(
                    hours=quarter_of_hour.hour, minutes=quarter_of_hour.quarter * 15
                ) <= timedelta(hours=current_date.hour, minutes=current_date.minute):
                    continue
                available_dates.append(
                    AvailableDate.register(
                        datetime(
                            year=current_date.year,
                            month=current_date.month,
                            day=current_date.day,
                            hour=quarter_of_hour.hour,
                            minute=quarter_of_hour.quarter * 15,
                        ),
                        slots_number,
                        self.id,
                    )
                )
            today = False
            current_date += timedelta(days=1)

        return available_dates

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
                    message=f"{in_advance_reservation_time} is out of <{MIN_IN_ADVANCE_TIME}, {MAX_IN_ADVANCE_TIME}> range",
                )
            )
