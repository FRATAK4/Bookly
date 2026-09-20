from dataclasses import dataclass


@dataclass
class Price:
    value: float
    currency: str
