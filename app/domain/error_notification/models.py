from dataclasses import dataclass


@dataclass(frozen=True)
class Notification:
    model: str
    field: str
    message: str
