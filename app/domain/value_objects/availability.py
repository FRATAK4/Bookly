from dataclasses import dataclass

from app.domain.constants import MAX_SLOTS_AVAILABLE
from app.domain.error_notification.interfaces import Notifiable
from app.domain.error_notification.models import Notification
from app.domain.value_objects.quarter_of_hour import QuarterOfHour


@dataclass(frozen=True)
class Availability(Notifiable):
    monday: dict[QuarterOfHour, int]
    tuesday: dict[QuarterOfHour, int]
    wednesday: dict[QuarterOfHour, int]
    thursday: dict[QuarterOfHour, int]
    friday: dict[QuarterOfHour, int]
    saturday: dict[QuarterOfHour, int]
    sunday: dict[QuarterOfHour, int]

    def __post_init__(self) -> None:
        for day_of_week, quarter_dict in vars(self).items():
            self._check_day_of_week(day_of_week, quarter_dict)

    def get_by_day_number(self, day_number: int) -> dict[QuarterOfHour, int]:
        day_dict = {
            0: self.monday,
            1: self.tuesday,
            2: self.wednesday,
            3: self.thursday,
            4: self.friday,
            5: self.saturday,
            6: self.sunday,
        }
        if day_number not in day_dict:
            raise ValueError("No such day number")
        return day_dict[day_number]

    def _check_day_of_week(
        self, day_of_week: str, quarters_dict: dict[QuarterOfHour, int]
    ) -> None:
        for quarter_of_hour, slots_number in quarters_dict.items():
            if not quarter_of_hour.is_valid():
                self.absorb(quarter_of_hour)
                continue
            if not 1 <= slots_number <= MAX_SLOTS_AVAILABLE:
                self.add_notification(
                    Notification(
                        model="Availability",
                        field=f"{day_of_week} {quarter_of_hour}",
                        message=f"{slots_number} is out of <1, {MAX_SLOTS_AVAILABLE}> range",
                    )
                )
