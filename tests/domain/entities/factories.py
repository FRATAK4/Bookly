import factory

from app.domain.entities.available_date import AvailableDate
from app.domain.entities.business import Business
from app.domain.entities.service import Service
from app.domain.entities.user import User


class UserFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = User


class BusinessFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Business


class ServiceFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Service


class AvailableDateFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = AvailableDate
