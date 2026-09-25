from abc import ABC

from app.domain.error_notification.models import Notification
from app.domain.exceptions import DomainValidationError


class NotifiableExecutor(ABC):
    _notifications: list[Notification] = []

    def add_notification(self, notification: Notification) -> None:
        self._notifications.append(notification)

    @property
    def notifications(self) -> list[Notification]:
        return self._notifications

    def execute_validation(self) -> None:
        if not self.is_valid():
            raise DomainValidationError([str(n) for n in self._notifications])

    def is_valid(self) -> bool:
        return not self._notifications
