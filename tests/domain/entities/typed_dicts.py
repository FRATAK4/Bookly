from __future__ import annotations

from datetime import datetime, timedelta
from typing import Callable, TypedDict
from uuid import UUID

from app.domain.value_objects.address import Address
from app.domain.value_objects.availability import Availability
from app.domain.value_objects.price import Price


class UserProfileDict(TypedDict, total=False):
    email: str
    phone: str
    name: str
    surname: str
    address: Address


class UserDict(UserProfileDict, total=False):
    password: str


class BusinessFieldsMapperDict(TypedDict, total=False):
    name: str
    description: str
    business_type: Callable[[str], str]
    service_count: str
    owners_email: str


class BusinessEditDict(TypedDict, total=False):
    name: str
    description: str
    address: Address
    business_type: str


class BusinessRegisterDict(BusinessEditDict, total=False):
    owners_email: str


class BusinessDict(BusinessRegisterDict, total=False):
    service_count: int


class ServiceFieldsMapperDict(TypedDict, total=False):
    name: str
    in_advance_reservation_time: Callable[[timedelta], str]


class ServiceEditDict(TypedDict, total=False):
    name: str
    price: Price


class ServiceDict(ServiceEditDict, total=False):
    availability: Availability
    in_advance_reservation_time: timedelta
    business_id: UUID


class AvailableDateRegisterDict(TypedDict, total=False):
    date: datetime
    slots_available: int
    service_id: UUID


class AvailableDateDict(AvailableDateRegisterDict, total=False):
    client_ids: set[UUID]
