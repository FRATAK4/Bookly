from dataclasses import dataclass

from app.domain.entities.service import Service
from app.domain.value_objects.address import Address


@dataclass
class Business:
    name: str
    description: str
    address: Address
    type: str
    services: list[Service]
    owners_email: str
