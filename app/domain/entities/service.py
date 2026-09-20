from dataclasses import dataclass

from app.domain.entities.price import Price
from app.domain.entities.reservation import Reservation


@dataclass
class Service:
    name: str
    price: Price
    reservations: list[Reservation]
