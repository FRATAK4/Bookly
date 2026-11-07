from __future__ import annotations

import random

import factory

from app.domain.constants import (
    COORDINATES_ACCURACY,
    CURRENCIES,
    MAX_PRICE,
    MAX_SLOTS_AVAILABLE,
    MIN_PRICE,
)
from app.domain.value_objects.address import Address
from app.domain.value_objects.availability import Availability
from app.domain.value_objects.price import Price
from app.domain.value_objects.quarter_of_hour import QuarterOfHour


def _random_coordinate(limit: int) -> float:
    scale = int(10**COORDINATES_ACCURACY)
    while True:
        scaled = random.randint(-limit * scale, limit * scale)
        if scaled % 10 != 0 and abs(scaled) >= scale // 10_000:
            return round(scaled / scale, COORDINATES_ACCURACY)


class AddressFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Address

    name = factory.Sequence(lambda n: f"address-name{n}")
    latitude = factory.LazyFunction(lambda: _random_coordinate(90))
    longitude = factory.LazyFunction(lambda: _random_coordinate(180))


class PriceFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Price

    value = factory.LazyFunction(
        lambda: round(random.randint(MIN_PRICE * 100, MAX_PRICE * 100) / 100, 2)
    )
    currency: factory.Iterator[Price, str] = factory.Iterator(CURRENCIES, cycle=True)


def _random_day_availability() -> dict[QuarterOfHour, int]:
    all_quarters = [
        QuarterOfHour(hour, quarter) for hour in range(24) for quarter in range(4)
    ]
    open_quarters = random.sample(all_quarters, random.randint(0, len(all_quarters)))
    return {
        quarter: random.randint(1, MAX_SLOTS_AVAILABLE) for quarter in open_quarters
    }


class AvailabilityFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Availability

    monday = factory.LazyFunction(_random_day_availability)
    tuesday = factory.LazyFunction(_random_day_availability)
    wednesday = factory.LazyFunction(_random_day_availability)
    thursday = factory.LazyFunction(_random_day_availability)
    friday = factory.LazyFunction(_random_day_availability)
    saturday = factory.LazyFunction(_random_day_availability)
    sunday = factory.LazyFunction(_random_day_availability)


class QuarterOfHourFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = QuarterOfHour

    hour = factory.LazyFunction(lambda: random.randint(0, 23))
    quarter = factory.LazyFunction(lambda: random.randint(0, 3))
