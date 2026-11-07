import random

import factory

from app.domain.constants import COORDINATES_ACCURACY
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


class AvailabilityFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Availability


class QuarterOfHourFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = QuarterOfHour
