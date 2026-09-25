from abc import ABC

from app.domain.error_notification.models import Notification


class Notifiable(ABC):
    _notifications: list[Notification] = []

    def add_notification(self, notification: Notification) -> None:
        self._notifications.append(notification)

    @property
    def notifications(self) -> list[Notification]:
        return self._notifications

    @property
    def notifications_str(self) -> list[str]:
        return [str(n) for n in self._notifications]

    def is_valid(self) -> bool:
        return not self._notifications
