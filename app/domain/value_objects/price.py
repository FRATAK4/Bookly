from __future__ import annotations

from dataclasses import dataclass

from app.domain.constants import CURRENCIES, MAX_PRICE, MIN_PRICE
from app.domain.error_notification.interfaces import Notifiable
from app.domain.error_notification.models import Notification


@dataclass(frozen=True)
class Price(Notifiable):
    value: float
    currency: str

    def __post_init__(self) -> None:
        self._check_value()
        self._check_currency()

    def edit_price(
        self, value: float | None = None, currency: str | None = None
    ) -> Price:
        new_value = value if value is not None else self.value
        new_currency = currency if currency is not None else self.currency
        return Price(new_value, new_currency)

    def _check_value(self) -> None:
        if str(self.value)[::-1].find(".") > 2:
            self.add_notification(
                Notification(
                    model="Price",
                    field="value",
                    message=f"{self.value} has to many decimal places",
                )
            )
        elif not MIN_PRICE <= self.value <= MAX_PRICE:
            self.add_notification(
                Notification(
                    model="Price",
                    field="value",
                    message=f"{self.value} is out of permissible range",
                )
            )

    def _check_currency(self) -> None:
        if self.currency not in CURRENCIES:
            self.add_notification(
                Notification(
                    model="Price",
                    field="currency",
                    message=f"{self.currency} is not used",
                )
            )
