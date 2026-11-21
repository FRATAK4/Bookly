from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from app.domain.constants import MAX_SLOTS_AVAILABLE
from app.domain.entities.entity import Entity
from app.domain.error_notification.interfaces import Notifiable
from app.domain.error_notification.models import Notification
from app.domain.exceptions import DomainError


class AvailableDate(Entity, Notifiable):
    def __init__(
        self,
        id_: UUID,
        date: datetime,
        slots_available: int,
        client_ids: set[UUID],
        service_id: UUID,
    ) -> None:
        super().__init__(id_)
        self.date = date
        self.slots_available = slots_available
        self.client_ids = client_ids
        self.service_id = service_id

    @classmethod
    def register(
        cls, date: datetime, slots_available: int, service_id: UUID
    ) -> AvailableDate:
        available_date = cls(uuid4(), date, slots_available, set(), service_id)
        available_date._check_date(date)
        available_date._check_slots_available(slots_available)
        return available_date

    def book(self, client_id: UUID) -> None:
        if self.date < datetime.now():
            raise DomainError(description=f"{self.date} is in the past")
        if self.slots_available < 1:
            raise DomainError(description=f"no slots available for {self.date}")
        if client_id in self.client_ids:
            raise DomainError(description=f"{self.date} is already booked by this user")
        self.slots_available -= 1
        self.client_ids.add(client_id)

    def unbook(self, client_id: UUID) -> None:
        if self.date < datetime.now():
            raise DomainError(description=f"{self.date} is in the past")
        if client_id not in self.client_ids:
            raise DomainError(description=f"{self.date} is not booked by this user")
        self.slots_available += 1
        self.client_ids.remove(client_id)

    def _check_date(self, date: datetime) -> None:
        if date < datetime.now():
            self.add_notification(
                Notification(
                    model="AvailableDate",
                    field="date",
                    message=f"{date} is in the past",
                )
            )
        if not all([date.minute % 15 == 0, date.second == 0, date.microsecond == 0]):
            self.add_notification(
                Notification(
                    model="AvailableDate",
                    field="date",
                    message=f"{date} is not at quarter of an hour",
                )
            )

    def _check_slots_available(self, slots_available: int) -> None:
        if not 0 < slots_available <= MAX_SLOTS_AVAILABLE:
            self.add_notification(
                Notification(
                    model="AvailableDate",
                    field="slots available",
                    message=f"{slots_available} is out of <1, {MAX_SLOTS_AVAILABLE}> range",
                )
            )
