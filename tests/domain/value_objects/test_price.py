import pytest

from app.domain.value_objects.price import Price
from tests.domain.value_objects.factories import PriceFactory


@pytest.mark.parametrize("price__value", [-1, 1000001, 43.342, -1.3124])
def test_invalid_value_adds_notification(price: Price) -> None:
    assert len(price.notifications) == 1
    assert price.notifications[0].field == "value"


@pytest.mark.parametrize("price__currency", ["usd", "qwerty"])
def test_invalid_currency_adds_notification(price: Price) -> None:
    assert len(price.notifications) == 1
    assert price.notifications[0].field == "currency"


@pytest.mark.parametrize(
    "price__value, price__currency", [(-23, "qwer"), (1315690, "svdv")]
)
def test_all_invalid_attributes_add_notifications_simultaneously(price: Price) -> None:
    assert [n.field for n in price.notifications] == ["value", "currency"]


@pytest.mark.parametrize("price__value", [0, 1000000])
def test_valid_object_on_boundaries_has_no_notifications(price: Price) -> None:
    assert price.is_valid()


def test_valid_object_has_no_notifications(price: Price) -> None:
    assert price.is_valid()


def test_edit_price_edits_only_given_attributes(
    price_factory: type[PriceFactory],
) -> None:
    price = price_factory.build(value=10, currency="USD")
    assert price.edit_price(value=20) == price_factory.build(
        value=20, currency=price.currency
    )
    assert price.edit_price(currency="PLN") == price_factory.build(
        value=price.value, currency="PLN"
    )
    assert price.edit_price(value=20, currency="PLN") == price_factory.build(
        value=20, currency="PLN"
    )
    assert price.edit_price() == price
