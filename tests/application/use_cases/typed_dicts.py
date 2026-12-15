from typing import TypedDict

from app.domain.entities.available_date import AvailableDate
from app.domain.entities.business import Business
from app.domain.entities.service import Service
from app.domain.entities.user import User


class FakeDatabaseDict(TypedDict):
    available_dates: set[AvailableDate]
    businesses: set[Business]
    services: set[Service]
    users: set[User]
