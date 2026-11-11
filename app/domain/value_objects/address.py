import re
from dataclasses import dataclass

from app.domain.constants import COORDINATES_ACCURACY, NAME_REGEX
from app.domain.error_notification.interfaces import Notifiable
from app.domain.error_notification.models import Notification


@dataclass(frozen=True)
class Address(Notifiable):
    name: str
    latitude: float
    longitude: float

    def __post_init__(self) -> None:
        self._check_name()
        self._check_latitude()
        self._check_longitude()

    def _check_name(self) -> None:
        if not re.fullmatch(NAME_REGEX["regex"], self.name):
            self.add_notification(
                Notification(
                    model="Address",
                    field="name",
                    message=f"{NAME_REGEX['description']}",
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
        if str(self.latitude)[::-1].find(".") > COORDINATES_ACCURACY:
            self.add_notification(
                Notification(
                    model="Address",
                    field="latitude",
                    message=f"number of {self.latitude} decimal places is greater than {COORDINATES_ACCURACY}",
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
        if str(self.longitude)[::-1].find(".") > COORDINATES_ACCURACY:
            self.add_notification(
                Notification(
                    model="Address",
                    field="longitude",
                    message=f"number of {self.longitude} decimal places is greater than {COORDINATES_ACCURACY}",
                )
            )
