from __future__ import annotations

from uuid import uuid4

import factory

from app.domain.entities.available_date import AvailableDate
from app.domain.entities.business import Business
from app.domain.entities.service import Service
from app.domain.entities.user import User
from app.domain.value_objects.address import Address
from tests.domain.value_objects.factories import AddressFactory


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


class ServiceFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = Service


class AvailableDateFactory(factory.Factory):  # type: ignore[type-arg]
    class Meta:
        model = AvailableDate
