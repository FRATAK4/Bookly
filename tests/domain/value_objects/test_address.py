import pytest

from app.domain.value_objects.address import Address


@pytest.mark.parametrize(
    "address__name", ["   Example 123", "Some address 4 3  ", "f" * 101, "s", "$kbrfol"]
)
def test_invalid_name_adds_notification(address: Address) -> None:
    assert len(address.notifications) == 1
    assert address.notifications[0].field == "name"


@pytest.mark.parametrize("address__latitude", [-90.12345, 90.12345, 40.123456])
def test_invalid_latitude_adds_notification(address: Address) -> None:
    assert len(address.notifications) == 1
    assert address.notifications[0].field == "latitude"


@pytest.mark.parametrize("address__longitude", [-180.12345, 180.12345, 12.1564754])
def test_invalid_longitude_adds_notification(address: Address) -> None:
    assert len(address.notifications) == 1
    assert address.notifications[0].field == "longitude"


@pytest.mark.parametrize(
    "address__name, address__latitude, address__longitude",
    [(" invalid name 123", 100, 180.5412), ("name 54$", 12.45245623, 200.65)],
)
def test_all_invalid_attributes_add_notifications_simultaneously(
    address: Address,
) -> None:
    assert [n.field for n in address.notifications] == ["name", "latitude", "longitude"]


@pytest.mark.parametrize(
    "address__latitude, address__longitude", [(-90, -180), (90, 180)]
)
def test_valid_object_on_boundaries_has_no_notifications(address: Address) -> None:
    assert address.is_valid()


def test_valid_object_has_no_notifications(address: Address) -> None:
    assert address.is_valid()
