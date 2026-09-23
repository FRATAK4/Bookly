from dataclasses import dataclass

from app.domain.constants import CURRENCIES, MAX_PRICE, MIN_PRICE
from app.domain.exceptions import DomainValidationError


@dataclass
class Price:
    value: float
    currency: str

    def __post_init__(self) -> None:
        self._check_value(self.value)
        self._check_currency(self.currency)

    def update_value(self, new_value: float) -> None:
        self._check_value(new_value)
        self.value = new_value

    def update_currency(self, new_currency: str) -> None:
        self._check_currency(new_currency)
        self.currency = new_currency

    @staticmethod
    def _check_value(value: float) -> None:
        message = None
        if str(value)[::-1].find(".") > 2:
            message = "price has to many decimal places"
        elif not MIN_PRICE <= value <= MAX_PRICE:
            message = "price is out of permissible range"
        if message is not None:
            raise DomainValidationError(
                model="Price", attribute="value", message=message
            )

    @staticmethod
    def _check_currency(currency: str) -> None:
        if currency not in CURRENCIES:
            raise DomainValidationError(
                model="Price", attribute="currency", message="currency is not used"
            )
