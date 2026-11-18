from __future__ import annotations

from typing import Callable, TypedDict

from app.domain.value_objects.address import Address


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
