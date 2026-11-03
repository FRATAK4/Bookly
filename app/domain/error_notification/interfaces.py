from __future__ import annotations

from abc import ABC
from typing import cast

from app.domain.error_notification.models import Notification
from app.domain.exceptions import DomainValidationError


class Notifiable(ABC):
    _notifications: list[Notification]

    @property
    def notifications(self) -> list[Notification]:
        if "_notifications" not in self.__dict__:
            object.__setattr__(self, "_notifications", [])
        return cast(list[Notification], self.__dict__["_notifications"])

    def add_notification(self, notification: Notification) -> None:
        self.notifications.append(notification)

    def clear_notifications(self) -> None:
        self.notifications.clear()

    def absorb(self, other: Notifiable) -> None:
        self.notifications.extend(other.notifications)

    def is_valid(self) -> bool:
        return not self.notifications


class NotifiableExecutor(Notifiable):
    def execute_validation(self) -> None:
        if not self.is_valid():
            errors = [str(n) for n in self.notifications]
            self.clear_notifications()
            raise DomainValidationError(errors)
