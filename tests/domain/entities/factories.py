from __future__ import annotations

import random
from datetime import datetime, timedelta
from uuid import UUID, uuid4

import factory

from app.domain.constants import (
    BUSINESS_TYPES,
    MAX_IN_ADVANCE_TIME,
    MAX_SLOTS_AVAILABLE,
    MIN_IN_ADVANCE_TIME,
)
from app.domain.entities.available_date import AvailableDate
from app.domain.entities.business import Business
from app.domain.entities.service import Service
from app.domain.entities.user import User
from app.domain.value_objects.address import Address
from app.domain.value_objects.availability import Availability
from app.domain.value_objects.price import Price
from tests.domain.value_objects.factories import (
    AddressFactory,
    AvailabilityFactory,
    PriceFactory,
)


class UserFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = User

    id_ = factory.LazyFunction(uuid4)
    email = factory.Sequence(lambda n: f"user_email{n}@example.com")
    phone: factory.Faker[User, str] = factory.Faker("numerify", text="+48#########")
    name = factory.Sequence(lambda n: f"user_name{n}")
    surname = factory.Sequence(lambda n: f"user_surname{n}")
    password = factory.Sequence(lambda n: f"user_password{n}")
    address: factory.SubFactory[User, Address] = factory.SubFactory(AddressFactory)


class BusinessFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Business

    id_ = factory.LazyFunction(uuid4)
    name = factory.Sequence(lambda n: f"business_name{n}")
    description = factory.Sequence(lambda n: f"some long decription {n}")
    address: factory.SubFactory[Business, Address] = factory.SubFactory(AddressFactory)
    business_type: factory.Iterator[str, str] = factory.Iterator(
        BUSINESS_TYPES, cycle=True
    )
    service_count = 0
    owners_email = email = factory.Sequence(lambda n: f"user_email{n}@example.com")


class ServiceFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Service

    id_ = factory.LazyFunction(uuid4)
    name = factory.Sequence(lambda n: f"service_name{n}")
    price: factory.SubFactory[Service, Price] = factory.SubFactory(PriceFactory)
    availability: factory.SubFactory[Service, Availability] = factory.SubFactory(
        AvailabilityFactory
    )
    in_advance_reservation_time = factory.LazyFunction(
        lambda: (
            MIN_IN_ADVANCE_TIME
            + timedelta(
                random.randint(
                    0, int((MAX_IN_ADVANCE_TIME - MIN_IN_ADVANCE_TIME).total_seconds())
                )
            )
        )
    )
    business_id = factory.LazyFunction(uuid4)


def _random_future_quarter_of_hour() -> datetime:
    quarter_of_hour = timedelta(minutes=15)
    now = datetime.now()
    next_quarter = (
        now.replace(minute=now.minute // 15 * 15, second=0, microsecond=0)
        + quarter_of_hour
    )
    max_quarters = MAX_IN_ADVANCE_TIME // quarter_of_hour
    return next_quarter + random.randint(0, max_quarters - 1) * quarter_of_hour


def _clients_number_range(slots_available: int) -> int:
    lower_range = 0 if slots_available > 0 else 1
    return random.randint(lower_range, MAX_SLOTS_AVAILABLE - slots_available)


class AvailableDateFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = AvailableDate

    id_ = factory.LazyFunction(uuid4)
    date = factory.LazyFunction(_random_future_quarter_of_hour)
    slots_available = factory.LazyFunction(
        lambda: random.randint(0, MAX_SLOTS_AVAILABLE)
    )
    client_ids: factory.LazyAttribute[AvailableDate, set[UUID]] = factory.LazyAttribute(
        lambda obj: set(
            [uuid4() for _ in range(_clients_number_range(obj.slots_available))]
        )
    )
    service_id = factory.LazyFunction(uuid4)
