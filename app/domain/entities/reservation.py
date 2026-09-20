from dataclasses import dataclass
from datetime import datetime


@dataclass
class Reservation:
    date: datetime
    slots_available: int
    client_emails: list[str]
