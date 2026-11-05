import factory

from app.domain.value_objects.address import Address
from app.domain.value_objects.availability import Availability
from app.domain.value_objects.price import Price
from app.domain.value_objects.quarter_of_hour import QuarterOfHour


class AddressFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Address


class PriceFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Price


class AvailabilityFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Availability


class QuarterOfHourFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = QuarterOfHour
