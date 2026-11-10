from dataclasses import dataclass

from app.domain.error_notification.interfaces import Notifiable, NotifiableExecutor


@dataclass(frozen=True)
class FakeNotifiableDataclass(Notifiable):
    pass


class FakeNotifiableExecutor(NotifiableExecutor):
    pass
