from __future__ import annotations

from dataclasses import dataclass

from app.domain.error_notification.interfaces import Notifiable
from app.domain.error_notification.models import Notification


@dataclass(frozen=True)
class QuarterOfHour(Notifiable):
    hour: int
    quarter: int

    def __post_init__(self) -> None:
        self._check_hour()
        self._check_quarter()

    def __str__(self) -> str:
        return str(self.hour) + ("00" if self.quarter == 0 else str(self.quarter * 15))

    def _check_hour(self) -> None:
        if not 0 <= self.hour <= 23:
            self.add_notification(
                Notification(
                    model="Quarter of hour",
                    field="hour",
                    message=f"{self.hour} is out of <0, 23> range",
                )
            )

    def _check_quarter(self) -> None:
        if not 0 <= self.quarter <= 3:
            self.add_notification(
                Notification(
                    model="Quarter of hour",
                    field="quarter",
                    message=f"{self.quarter} is out of <0, 3> range",
                )
            )
