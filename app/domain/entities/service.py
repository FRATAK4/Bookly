from dataclasses import dataclass

from app.domain.entities.reservation import Reservation
from app.domain.value_objects.price import Price


@dataclass
class Service:
    name: str
    price: Price
    reservations: list[Reservation]
