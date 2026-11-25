from pytest_factoryboy import register

from tests.domain.entities.factories import (
    AvailableDateFactory,
    BusinessFactory,
    ServiceFactory,
    UserFactory,
)
from tests.domain.value_objects.factories import (
    AddressFactory,
    AvailabilityFactory,
    PriceFactory,
    QuarterOfHourFactory,
)

register(UserFactory)
register(BusinessFactory)
register(ServiceFactory)
register(AvailableDateFactory)

register(AddressFactory)
register(PriceFactory)
register(AvailabilityFactory)
register(QuarterOfHourFactory)
