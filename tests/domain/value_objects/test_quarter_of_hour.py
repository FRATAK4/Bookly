import pytest

from app.domain.value_objects.quarter_of_hour import QuarterOfHour
from tests.domain.value_objects.factories import QuarterOfHourFactory


@pytest.mark.parametrize("quarter_of_hour__hour", [-1, 24])
def test_invalid_hour_adds_notification(quarter_of_hour: QuarterOfHour) -> None:
    assert len(quarter_of_hour.notifications) == 1
    assert quarter_of_hour.notifications[0].field == "hour"


@pytest.mark.parametrize("quarter_of_hour__quarter", [-1, 4])
def test_invalid_quarter_adds_notification(quarter_of_hour: QuarterOfHour) -> None:
    assert len(quarter_of_hour.notifications) == 1
    assert quarter_of_hour.notifications[0].field == "quarter"


@pytest.mark.parametrize(
    "quarter_of_hour__hour, quarter_of_hour__quarter", [(-1, -1), (24, 4)]
)
def test_all_invalid_attributes_add_notifications_simultaneously(
    quarter_of_hour: QuarterOfHour,
) -> None:
    assert [n.field for n in quarter_of_hour.notifications] == ["hour", "quarter"]


@pytest.mark.parametrize(
    "quarter_of_hour__hour, quarter_of_hour__quarter", [(0, 0), (23, 3)]
)
def test_valid_object_on_boundaries_has_no_notifications(
    quarter_of_hour: QuarterOfHour,
) -> None:
    assert quarter_of_hour.is_valid()


def test_valid_object_has_no_notifications(quarter_of_hour: QuarterOfHour) -> None:
    assert quarter_of_hour.is_valid()


@pytest.mark.parametrize(
    "hour, quarter, expected",
    [(0, 0, "00:00"), (9, 1, "09:15"), (12, 2, "12:30"), (23, 3, "23:45")],
)
def test_str_formats_as_hh_mm(
    quarter_of_hour_factory: type[QuarterOfHourFactory],
    hour: int,
    quarter: int,
    expected: str,
) -> None:
    assert str(quarter_of_hour_factory.build(hour=hour, quarter=quarter)) == expected
