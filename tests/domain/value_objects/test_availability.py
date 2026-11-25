import pytest

from app.domain.constants import MAX_SLOTS_AVAILABLE
from app.domain.value_objects.availability import Availability
from tests.domain.value_objects.factories import QuarterOfHourFactory


@pytest.mark.parametrize(
    "availability__monday, availability__thursday, expected",
    [
        (
            {
                QuarterOfHourFactory.build(hour=2, quarter=0): 0,
                QuarterOfHourFactory.build(hour=15, quarter=2): MAX_SLOTS_AVAILABLE + 1,
            },
            {
                QuarterOfHourFactory.build(hour=3, quarter=1): 3,
                QuarterOfHourFactory.build(hour=4, quarter=0): MAX_SLOTS_AVAILABLE
                + 1000,
            },
            ["monday 02:00", "monday 15:30", "thursday 04:00"],
        ),
        (
            {
                QuarterOfHourFactory.build(hour=5, quarter=1): 1,
                QuarterOfHourFactory.build(hour=6, quarter=0): MAX_SLOTS_AVAILABLE,
            },
            {
                QuarterOfHourFactory.build(hour=0, quarter=0): 3,
                QuarterOfHourFactory.build(hour=10, quarter=2): MAX_SLOTS_AVAILABLE
                + 130,
            },
            ["thursday 10:30"],
        ),
    ],
)
def test_invalid_slots_number_adds_notification(
    availability: Availability, expected: list[str]
) -> None:
    assert [n.field for n in availability.notifications] == expected


@pytest.mark.parametrize(
    "availability__tuesday, expected",
    [
        (
            {
                QuarterOfHourFactory.build(hour=-2, quarter=6): 4,
                QuarterOfHourFactory.build(hour=4, quarter=5): 5,
            },
            ["hour", "quarter", "quarter"],
        )
    ],
)
def test_invalid_quarter_of_hour_adds_notification(
    availability: Availability, expected: list[str]
) -> None:
    assert [(n.model, n.field) for n in availability.notifications] == [
        ("Quarter of hour", field) for field in expected
    ]


@pytest.mark.parametrize(
    "availability__monday, availability__thursday, expected",
    [
        (
            {
                QuarterOfHourFactory.build(hour=50, quarter=-1): 0,
                QuarterOfHourFactory.build(hour=15, quarter=2): MAX_SLOTS_AVAILABLE + 1,
            },
            {
                QuarterOfHourFactory.build(hour=3, quarter=1): 3,
                QuarterOfHourFactory.build(hour=30, quarter=0): MAX_SLOTS_AVAILABLE
                + 145,
            },
            [
                {"model": "Quarter of hour", "field": "hour"},
                {"model": "Quarter of hour", "field": "quarter"},
                {"model": "Availability", "field": "monday 15:30"},
                {"model": "Quarter of hour", "field": "hour"},
            ],
        ),
        (
            {
                QuarterOfHourFactory.build(hour=5, quarter=1): 3,
                QuarterOfHourFactory.build(hour=6, quarter=0): 7,
            },
            {
                QuarterOfHourFactory.build(hour=0, quarter=0): 3,
                QuarterOfHourFactory.build(hour=10, quarter=5): MAX_SLOTS_AVAILABLE
                + 100,
            },
            [{"model": "Quarter of hour", "field": "quarter"}],
        ),
    ],
)
def test_invalid_quarter_of_hour_add_notification_and_skips_potential_slots_number_notification(
    availability: Availability, expected: list[dict[str, str]]
) -> None:
    assert [(n.model, n.field) for n in availability.notifications] == [
        (e["model"], e["field"]) for e in expected
    ]


def test_valid_object_has_no_notifications(availability: Availability) -> None:
    assert availability.is_valid()


def test_get_by_day_number_returns_correct_availability(
    availability: Availability,
) -> None:
    day_dict = {
        0: availability.monday,
        1: availability.tuesday,
        2: availability.wednesday,
        3: availability.thursday,
        4: availability.friday,
        5: availability.saturday,
        6: availability.sunday,
    }
    for number, day in day_dict.items():
        assert availability.get_by_day_number(number) == day


@pytest.mark.parametrize("day_number", [-1, 7])
def test_get_by_day_number_raises_for_invalid_day_number(
    availability: Availability, day_number: int
) -> None:
    with pytest.raises(ValueError):
        availability.get_by_day_number(day_number)
