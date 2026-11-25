from datetime import datetime
from typing import Unpack
from uuid import UUID, uuid4

import pytest
from pytest_factoryboy import LazyFixture

from app.domain.constants import MAX_SLOTS_AVAILABLE
from app.domain.entities.available_date import AvailableDate
from app.domain.exceptions import DomainError
from tests.domain.entities.typed_dicts import (
    AvailableDateRegisterDict,
)


def _get_available_date_register_attributes(
    available_date: AvailableDate,
) -> AvailableDateRegisterDict:
    return {
        "date": available_date.date,
        "slots_available": available_date.slots_available,
        "service_id": available_date.service_id,
    }


def _register(
    available_date: AvailableDate, **overrides: Unpack[AvailableDateRegisterDict]
) -> AvailableDate:
    attributes: AvailableDateRegisterDict = {
        **_get_available_date_register_attributes(available_date),
        **overrides,
    }
    return AvailableDate.register(**attributes)


@pytest.mark.freeze_time("2019-12-31")
@pytest.mark.parametrize(
    "date",
    [
        datetime(year=2019, month=12, day=30, minute=30),
        datetime(year=2020, month=2, day=1, minute=31),
        datetime(year=2020, month=2, day=1, minute=15, second=1),
        datetime(year=2020, month=2, day=1, minute=45, microsecond=1),
    ],
)
def test_only_one_violated_date_rule_adds_notification(
    available_date: AvailableDate, date: datetime
) -> None:
    available_date_registered = _register(available_date, date=date)
    assert [n.field for n in available_date_registered.notifications] == ["date"]


@pytest.mark.freeze_time("2019-12-31")
@pytest.mark.parametrize(
    "date",
    [
        datetime(year=2018, month=1, day=1, minute=31),
        datetime(year=2019, month=2, day=1, minute=30, second=2),
        datetime(year=2019, month=2, day=1, minute=30, microsecond=1),
    ],
)
def test_two_violated_date_rules_adds_notification(
    available_date: AvailableDate, date: datetime
) -> None:
    available_date_registered = _register(available_date, date=date)
    assert [n.field for n in available_date_registered.notifications] == [
        "date",
        "date",
    ]


@pytest.mark.parametrize("slots_available", [0, MAX_SLOTS_AVAILABLE + 1])
def test_invalid_slots_available_adds_notification(
    available_date: AvailableDate, slots_available: int
) -> None:
    available_date_registered = _register(
        available_date, slots_available=slots_available
    )
    assert [n.field for n in available_date_registered.notifications] == [
        "slots available"
    ]


@pytest.mark.freeze_time("2019-12-31")
@pytest.mark.parametrize(
    "date, slots_available",
    [
        (datetime(year=2019, month=2, day=1, minute=30, second=2), 0),
        (datetime(year=2019, month=2, day=1, minute=31), MAX_SLOTS_AVAILABLE + 1),
    ],
)
def test_all_invalid_attributes_add_notifications_simultaneously(
    available_date: AvailableDate, date: datetime, slots_available: int
) -> None:
    available_date_registered = _register(
        available_date, date=date, slots_available=slots_available
    )
    assert [n.field for n in available_date_registered.notifications] == [
        "date",
        "date",
        "slots available",
    ]


@pytest.mark.freeze_time("2019-12-31")
@pytest.mark.parametrize(
    "date, slots_available",
    [
        (datetime(year=2019, month=12, day=31), 1),
        (datetime(year=2019, month=12, day=31), MAX_SLOTS_AVAILABLE),
    ],
)
def test_valid_object_on_boundaries_has_no_notifications(
    available_date: AvailableDate, date: datetime, slots_available: int
) -> None:
    available_date_registered = _register(
        available_date, date=date, slots_available=slots_available
    )
    assert available_date_registered.is_valid()


def test_valid_object_has_no_notifications(available_date: AvailableDate) -> None:
    available_date_registered = _register(
        available_date, slots_available=max(1, available_date.slots_available)
    )
    assert available_date_registered.is_valid()


def test_register_returns_available_date_instance_with_own_id_and_empty_client_ids(
    available_date: AvailableDate,
) -> None:
    available_date_attributes = _get_available_date_register_attributes(available_date)

    available_date_registered = AvailableDate.register(**available_date_attributes)
    available_date_registered_attributes = _get_available_date_register_attributes(
        available_date_registered
    )

    assert available_date_registered_attributes == available_date_attributes
    assert available_date_registered.id != available_date.id
    assert available_date_registered.client_ids == set()


@pytest.mark.freeze_time("2020-12-10")
@pytest.mark.parametrize(
    "available_date__date, available_date__client_ids",
    [(datetime(year=2020, month=12, day=9), set())],
)
def test_book_raises_for_past_date_without_booking(
    available_date: AvailableDate,
) -> None:
    slots_available = available_date.slots_available
    with pytest.raises(DomainError) as e:
        available_date.book(uuid4())
    assert e.value.description == f"{available_date.date} is in the past"
    assert available_date.slots_available == slots_available
    assert available_date.client_ids == set()


@pytest.mark.parametrize("available_date__slots_available", [0])
def test_book_raises_for_no_slots_available_without_booking(
    available_date: AvailableDate,
) -> None:
    client_ids = available_date.client_ids.copy()
    with pytest.raises(DomainError) as e:
        available_date.book(uuid4())
    assert e.value.description == f"no slots available for {available_date.date}"
    assert available_date.slots_available == 0
    assert available_date.client_ids == client_ids


@pytest.mark.parametrize("available_date__slots_available", [2])
def test_book_raises_for_already_booked_without_booking(
    available_date: AvailableDate,
) -> None:
    client_id = uuid4()
    available_date.book(client_id)
    with pytest.raises(DomainError) as e:
        available_date.book(client_id)
    assert (
        e.value.description == f"{available_date.date} is already booked by this user"
    )
    assert available_date.slots_available == 1


@pytest.mark.parametrize("available_date__slots_available", [1])
def test_book_decreases_slots_available_and_adds_to_client_ids(
    available_date: AvailableDate,
) -> None:
    client_id = uuid4()
    assert client_id not in available_date.client_ids
    available_date.book(client_id)
    assert client_id in available_date.client_ids
    assert available_date.slots_available == 0


@pytest.mark.freeze_time("2020-12-10")
@pytest.mark.parametrize("client_id", [uuid4()])
@pytest.mark.parametrize(
    "available_date__date, available_date__client_ids",
    [
        (
            datetime(year=2020, month=12, day=9),
            LazyFixture(lambda client_id: {client_id}),
        )
    ],
)
def test_unbook_raises_for_past_date_without_unbooking(
    available_date: AvailableDate, client_id: UUID
) -> None:
    slots_available = available_date.slots_available
    with pytest.raises(DomainError) as e:
        available_date.unbook(client_id)
    assert e.value.description == f"{available_date.date} is in the past"
    assert available_date.slots_available == slots_available
    assert available_date.client_ids == {client_id}


def test_unbook_raises_for_not_booked_without_unbooking(
    available_date: AvailableDate,
) -> None:
    slots_available = available_date.slots_available
    client_ids = available_date.client_ids.copy()
    with pytest.raises(DomainError) as e:
        available_date.unbook(uuid4())
    assert e.value.description == f"{available_date.date} is not booked by this user"
    assert available_date.slots_available == slots_available
    assert available_date.client_ids == client_ids


@pytest.mark.parametrize("client_id", [uuid4()])
@pytest.mark.parametrize(
    "available_date__slots_available, available_date__client_ids",
    [(0, LazyFixture(lambda client_id: {client_id}))],
)
def test_unbook_increases_slots_available_and_removes_from_client_ids(
    available_date: AvailableDate, client_id: UUID
) -> None:
    available_date.unbook(client_id)
    assert available_date.slots_available == 1
    assert available_date.client_ids == set()
