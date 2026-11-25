from dataclasses import dataclass

from app.domain.constants import NOTIFICATION_FORMAT


@dataclass(frozen=True)
class Notification:
    model: str
    field: str
    message: str

    def __str__(self) -> str:
        return NOTIFICATION_FORMAT(self.model, self.field, self.message)
