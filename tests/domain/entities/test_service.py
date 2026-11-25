from datetime import datetime, timedelta

import pytest
from freezegun.api import FakeDatetime, FrozenDateTimeFactory
from pytest_lazy_fixtures import lf

from app.domain.constants import (
    MAX_IN_ADVANCE_TIME,
    MAX_PRICE,
    MAX_SLOTS_AVAILABLE,
    MIN_IN_ADVANCE_TIME,
    MIN_PRICE,
    NAME_REGEX,
    NOTIFICATION_FORMAT,
    VALIDATION_ERROR_DESCRIPTION_FORMAT,
)
from app.domain.entities.available_date import AvailableDate
from app.domain.entities.service import Service
from app.domain.exceptions import DomainValidationError
from app.domain.value_objects.availability import Availability
from app.domain.value_objects.price import Price
from tests.domain.entities.factories import ServiceFactory
from tests.domain.entities.typed_dicts import (
    AvailableDateDict,
    ServiceDict,
    ServiceEditDict,
    ServiceFieldsMapperDict,
)
from tests.domain.value_objects.factories import (
    AvailabilityFactory,
    PriceFactory,
    QuarterOfHourFactory,
)

_service_fields_mapper: ServiceFieldsMapperDict = {
    "name": NOTIFICATION_FORMAT("Service", "name", NAME_REGEX["description"]),
    "in_advance_reservation_time": lambda in_advance_reservation_time: (
        NOTIFICATION_FORMAT(
            "Service",
            "in advance reservation time",
            f"{in_advance_reservation_time} is out of <{MIN_IN_ADVANCE_TIME}, {MAX_IN_ADVANCE_TIME}> range",
        )
    ),
}


def _generate_parameters(
    name: str | None = None,
    price: Price | None = None,
    availability: Availability | None = None,
    in_advance_reservation_time: timedelta | None = None,
) -> tuple[ServiceDict, str]:
    attributes: ServiceDict = {}
    errors = []
    if name is not None:
        attributes["name"] = name
        errors.append(_service_fields_mapper["name"])
    if price is not None:
        attributes["price"] = price
        errors.extend(
            [
                NOTIFICATION_FORMAT(n.model, n.field, n.message)
                for n in price.notifications
            ]
        )
    if availability is not None:
        attributes["availability"] = availability
        errors.extend(
            [
                NOTIFICATION_FORMAT(n.model, n.field, n.message)
                for n in availability.notifications
            ]
        )
    if in_advance_reservation_time is not None:
        attributes["in_advance_reservation_time"] = in_advance_reservation_time
        errors.append(
            _service_fields_mapper["in_advance_reservation_time"](
                in_advance_reservation_time
            )
        )

    return attributes, VALIDATION_ERROR_DESCRIPTION_FORMAT(errors)


def _generate_edit_test_cases() -> list[tuple[ServiceDict, str]]:
    return [
        _generate_parameters(name="a"),
        _generate_parameters(name="a" * 101),
        _generate_parameters(name="name$"),
        _generate_parameters(name=" invalid"),
        _generate_parameters(price=PriceFactory.build(value=MIN_PRICE - 1)),
        _generate_parameters(price=PriceFactory.build(value=MAX_PRICE + 1)),
        _generate_parameters(price=PriceFactory.build(value=10.123)),
        _generate_parameters(price=PriceFactory.build(currency="invalid")),
        _generate_parameters(price=PriceFactory.build(value=-1, currency="invalid")),
        _generate_parameters(
            name="$name", price=PriceFactory.build(value=-1, currency="invalid")
        ),
    ]


@pytest.mark.parametrize(
    "attributes, expected_description",
    _generate_edit_test_cases()
    + [
        _generate_parameters(
            availability=AvailabilityFactory.build(
                monday={QuarterOfHourFactory.build(hour=9, quarter=0): 0}
            )
        ),
        _generate_parameters(
            availability=AvailabilityFactory.build(
                monday={
                    QuarterOfHourFactory.build(hour=9, quarter=0): MAX_SLOTS_AVAILABLE
                    + 1
                }
            )
        ),
        _generate_parameters(
            availability=AvailabilityFactory.build(
                monday={QuarterOfHourFactory.build(hour=9, quarter=0): 0},
                friday={QuarterOfHourFactory.build(hour=15, quarter=3): -1},
            )
        ),
        _generate_parameters(
            in_advance_reservation_time=MIN_IN_ADVANCE_TIME - timedelta(seconds=1)
        ),
        _generate_parameters(
            in_advance_reservation_time=MAX_IN_ADVANCE_TIME + timedelta(seconds=1)
        ),
        _generate_parameters(in_advance_reservation_time=timedelta(0)),
        _generate_parameters(
            name="$name",
            price=PriceFactory.build(value=-1, currency="invalid"),
            availability=AvailabilityFactory.build(
                monday={QuarterOfHourFactory.build(hour=9, quarter=0): 0}
            ),
            in_advance_reservation_time=MAX_IN_ADVANCE_TIME + timedelta(days=1),
        ),
    ],
)
def test_invalid_attributes_raise_properly_described_exceptions(
    service_factory: type[ServiceFactory],
    attributes: ServiceDict,
    expected_description: str,
) -> None:
    with pytest.raises(DomainValidationError) as e:
        service_factory.build(**attributes)
    assert e.value.description == expected_description


@pytest.mark.parametrize(
    "service__name, service__in_advance_reservation_time",
    [
        ("aa", MIN_IN_ADVANCE_TIME),
        ("a" * 100, MAX_IN_ADVANCE_TIME),
    ],
)
def test_valid_object_on_boundaries_has_no_notifications(service: Service) -> None:
    assert service.is_valid()


def test_valid_object_has_no_notifications(service: Service) -> None:
    assert service.is_valid()


def _get_service_edit_attributes(service: Service) -> ServiceEditDict:
    return ServiceEditDict(name=service.name, price=service.price)


def _get_service_attributes(service: Service) -> ServiceDict:
    return ServiceDict(
        **_get_service_edit_attributes(service),
        availability=service.availability,
        in_advance_reservation_time=service.in_advance_reservation_time,
        business_id=service.business_id,
    )


def test_register_returns_service_instance_with_own_id(service: Service) -> None:
    service_attributes = _get_service_attributes(service)

    service_registered = Service.register(**service_attributes)
    service_registered_attributes = _get_service_attributes(service_registered)
    assert service_attributes == service_registered_attributes
    assert service_registered.id != service.id


@pytest.mark.parametrize(
    "attributes, expected_description",
    _generate_edit_test_cases()
    + [
        (
            {"name": "#invalid", "price": PriceFactory.build(value=MAX_PRICE)},
            VALIDATION_ERROR_DESCRIPTION_FORMAT([_service_fields_mapper["name"]]),
        )
    ],
)
def test_edit_with_invalid_attributes_raise_properly_described_exceptions_without_changing_object(
    service: Service, attributes: ServiceEditDict, expected_description: str
) -> None:
    service_original_attributes = _get_service_edit_attributes(service)
    with pytest.raises(DomainValidationError) as e:
        service.edit(**attributes)
    assert e.value.description == expected_description
    assert _get_service_edit_attributes(service) == service_original_attributes
    assert service.is_valid()


@pytest.mark.parametrize(
    "attributes",
    [
        ServiceEditDict(name="valid"),
        ServiceEditDict(price=PriceFactory.build()),
        ServiceEditDict(name="valid", price=PriceFactory.build()),
        ServiceEditDict(),
    ],
)
def test_edit_with_valid_attributes_add_no_notifications_and_change_only_them(
    service_factory: type[ServiceFactory], attributes: ServiceEditDict
) -> None:
    service = service_factory.build()
    service_original_attributes = _get_service_edit_attributes(service)

    service.edit(**attributes)
    expected_attributes = {**service_original_attributes, **attributes}

    assert _get_service_edit_attributes(service) == expected_attributes
    assert service.is_valid()


def _get_available_date_attributes(available_date: AvailableDate) -> AvailableDateDict:
    return {
        "date": available_date.date,
        "slots_available": available_date.slots_available,
        "client_ids": available_date.client_ids,
        "service_id": available_date.service_id,
    }


@pytest.mark.parametrize(
    "service__in_advance_reservation_time, service__availability, datetime_now, expected_attributes_list",
    [
        (
            timedelta(days=7),
            AvailabilityFactory.build(
                monday={
                    QuarterOfHourFactory.build(hour=9, quarter=0): 1,
                    QuarterOfHourFactory.build(hour=10, quarter=0): 1,
                },
                tuesday={},
                wednesday={},
                thursday={},
                friday={
                    QuarterOfHourFactory.build(hour=15, quarter=3): MAX_SLOTS_AVAILABLE,
                    QuarterOfHourFactory.build(hour=17, quarter=2): MAX_SLOTS_AVAILABLE,
                },
                saturday={},
                sunday={},
            ),
            datetime(
                year=2026, month=11, day=2, hour=8, minute=50, second=23, microsecond=3
            ),
            [
                {
                    "date": FakeDatetime(year=2026, month=11, day=2, hour=9, minute=0),
                    "slots_available": 1,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
                {
                    "date": FakeDatetime(year=2026, month=11, day=2, hour=10, minute=0),
                    "slots_available": 1,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
                {
                    "date": FakeDatetime(
                        year=2026, month=11, day=6, hour=15, minute=45
                    ),
                    "slots_available": MAX_SLOTS_AVAILABLE,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
                {
                    "date": FakeDatetime(
                        year=2026, month=11, day=6, hour=17, minute=30
                    ),
                    "slots_available": MAX_SLOTS_AVAILABLE,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
            ],
        ),
        (
            timedelta(days=8),
            AvailabilityFactory.build(
                monday={
                    QuarterOfHourFactory.build(hour=9, quarter=2): 1,
                    QuarterOfHourFactory.build(hour=9, quarter=3): 2,
                },
                tuesday={},
                wednesday={},
                thursday={},
                friday={},
                saturday={},
                sunday={},
            ),
            datetime(year=2026, month=11, day=2, hour=9, minute=20),
            [
                {
                    "date": FakeDatetime(year=2026, month=11, day=2, hour=9, minute=30),
                    "slots_available": 1,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
                {
                    "date": FakeDatetime(year=2026, month=11, day=2, hour=9, minute=45),
                    "slots_available": 2,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
                {
                    "date": FakeDatetime(year=2026, month=11, day=9, hour=9, minute=30),
                    "slots_available": 1,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
                {
                    "date": FakeDatetime(year=2026, month=11, day=9, hour=9, minute=45),
                    "slots_available": 2,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
            ],
        ),
        (
            timedelta(days=7),
            AvailabilityFactory.build(
                monday={
                    QuarterOfHourFactory.build(hour=8, quarter=0): 1,
                    QuarterOfHourFactory.build(hour=9, quarter=0): 2,
                    QuarterOfHourFactory.build(hour=9, quarter=2): 2,
                },
                tuesday={},
                wednesday={},
                thursday={},
                friday={},
                saturday={},
                sunday={},
            ),
            datetime(year=2026, month=11, day=2, hour=8, minute=50),
            [
                {
                    "date": FakeDatetime(year=2026, month=11, day=2, hour=9, minute=0),
                    "slots_available": 2,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
                {
                    "date": FakeDatetime(year=2026, month=11, day=2, hour=9, minute=30),
                    "slots_available": 2,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
                {
                    "date": FakeDatetime(year=2026, month=11, day=9, hour=8, minute=0),
                    "slots_available": 1,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
            ],
        ),
        (
            timedelta(days=7),
            AvailabilityFactory.build(
                monday={},
                tuesday={},
                wednesday={},
                thursday={},
                friday={},
                saturday={},
                sunday={},
            ),
            datetime(year=2026, month=11, day=2, hour=8, minute=50),
            [],
        ),
        (
            timedelta(days=7, hours=20),
            AvailabilityFactory.build(
                monday={},
                tuesday={QuarterOfHourFactory.build(hour=3, quarter=0): 1},
                wednesday={},
                thursday={},
                friday={},
                saturday={},
                sunday={},
            ),
            datetime(year=2026, month=11, day=2, hour=8, minute=0),
            [
                {
                    "date": FakeDatetime(year=2026, month=11, day=3, hour=3, minute=0),
                    "slots_available": 1,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
                {
                    "date": FakeDatetime(year=2026, month=11, day=10, hour=3, minute=0),
                    "slots_available": 1,
                    "client_ids": set(),
                    "service_id": lf("service.id"),
                },
            ],
        ),
    ],
)
def test_initialize_available_dates_returns_correct_list(
    service: Service,
    freezer: FrozenDateTimeFactory,
    datetime_now: datetime,
    expected_attributes_list: list[AvailableDate],
) -> None:
    freezer.move_to(datetime_now)
    available_dates = service.initialize_available_dates()
    assert expected_attributes_list == [
        _get_available_date_attributes(available_date)
        for available_date in available_dates
    ]
