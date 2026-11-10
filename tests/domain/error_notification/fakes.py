from dataclasses import dataclass

from app.domain.error_notification.interfaces import Notifiable


@dataclass(frozen=True)
class FakeNotifiableDataclass(Notifiable):
    pass
