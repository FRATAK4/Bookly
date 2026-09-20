from dataclasses import dataclass

from app.domain.value_objects.address import Address


@dataclass
class User:
    email: str
    phone: str
    name: str
    surname: str
    password: str
    address: Address
