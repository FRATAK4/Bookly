from dataclasses import dataclass

from app.domain.constants import COORDINATES_ACCURACY, MAX_NAME_LENGTH
from app.domain.error_notification.interfaces import NotifiableExecutor
from app.domain.error_notification.models import Notification


@dataclass(frozen=True)
class Address(NotifiableExecutor):
    name: str
    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        self._check_name()
        self._check_latitude()
        self._check_longitude()
        self.execute_validation()

    def _check_name(self) -> None:
        if self.name.strip() != self.name:
            self.add_notification(
                Notification(
                    model="Address",
                    field="name",
                    message=f"{self.name} is not stripped",
                )
            )
        if 0 < len(self.name) <= MAX_NAME_LENGTH:
            self.add_notification(
                Notification(
                    model="Address",
                    field="name",
                    message=f"length of {self.name} is out of permissible range",
                )
            )

    def _check_latitude(self) -> None:
        if not -90.0 <= self.latitude <= 90:
            self.add_notification(
                Notification(
                    model="Address",
                    field="latitude",
                    message=f"{self.latitude} is out of <-90, 90> range",
                )
            )
        if str(self.latitude)[::-1].find(".") != COORDINATES_ACCURACY:
            self.add_notification(
                Notification(
                    model="Address",
                    field="latitude",
                    message=f"number of {self.latitude} decimal places is not {COORDINATES_ACCURACY}",
                )
            )

    def _check_longitude(self) -> None:
        if not -180.0 <= self.longitude <= 180.0:
            self.add_notification(
                Notification(
                    model="Address",
                    field="longitude",
                    message=f"{self.longitude} is out of <-180, 180> range",
                )
            )
        if str(self.longitude)[::-1].find(".") != COORDINATES_ACCURACY:
            self.add_notification(
                Notification(
                    model="Address",
                    field="longitude",
                    message=f"number of {self.longitude} decimal places is not {COORDINATES_ACCURACY}",
                )
            )
