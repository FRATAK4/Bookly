from dataclasses import dataclass


@dataclass(frozen=True)
class Address:
    name: str
    latitude: float
    longitude: float
