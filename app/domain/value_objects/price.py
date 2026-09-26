from __future__ import annotations

from dataclasses import dataclass

from app.domain.constants import CURRENCIES, MAX_PRICE, MIN_PRICE
from app.domain.error_notification.interfaces import NotifiableExecutor
from app.domain.error_notification.models import Notification


@dataclass(frozen=True)
class Price(NotifiableExecutor):
    value: float
    currency: str

    def __post_init__(self) -> None:
        self._check_value(self.value)
        self._check_currency(self.currency)
        self.execute_validation()

    def update_value(self, new_value: float) -> Price:
        self._check_value(new_value)
        self.execute_validation()
        return Price(new_value, self.currency)

    def update_currency(self, new_currency: str) -> Price:
        self._check_currency(new_currency)
        self.execute_validation()
        return Price(self.value, new_currency)

    def _check_value(self, value: float) -> None:
        if str(value)[::-1].find(".") > 2:
            self.add_notification(
                Notification(
                    model="Price",
                    field="value",
                    message=f"{value} has to many decimal places",
                )
            )
        elif not MIN_PRICE <= value <= MAX_PRICE:
            self.add_notification(
                Notification(
                    model="Price",
                    field="value",
                    message=f"{value} is out of permissible range",
                )
            )

    def _check_currency(self, currency: str) -> None:
        if currency not in CURRENCIES:
            self.add_notification(
                Notification(
                    model="Price", field="currency", message=f"{currency} is not used"
                )
            )
