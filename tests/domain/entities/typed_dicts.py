from __future__ import annotations

from typing import TypedDict

from app.domain.value_objects.address import Address


class UserProfileDict(TypedDict, total=False):
    email: str
    phone: str
    name: str
    surname: str
    address: Address


class UserDict(UserProfileDict, total=False):
    password: str
