import pytest

from app.domain.constants import (
    BUSINESS_TYPES,
    DESCRIPTION_REGEX,
    EMAIL_REGEX,
    MAX_SERVICE_COUNT,
    NAME_REGEX,
    NOTIFICATION_FORMAT,
    VALIDATION_ERROR_DESCRIPTION_FORMAT,
)
from app.domain.entities.business import Business
from app.domain.exceptions import DomainValidationError
from app.domain.value_objects.address import Address
from tests.domain.entities.factories import BusinessFactory
from tests.domain.entities.typed_dicts import (
    BusinessDict,
    BusinessEditDict,
    BusinessFieldsMapperDict,
    BusinessRegisterDict,
)
from tests.domain.value_objects.factories import AddressFactory

_business_fields_mapper: BusinessFieldsMapperDict = {
    "name": NOTIFICATION_FORMAT("Business", "name", NAME_REGEX["description"]),
    "description": NOTIFICATION_FORMAT(
        "Business", "description", DESCRIPTION_REGEX["description"]
    ),
    "business_type": lambda business_type: NOTIFICATION_FORMAT(
        "Business", "business type", f"{business_type} is not one of {BUSINESS_TYPES}"
    ),
    "service_count": NOTIFICATION_FORMAT(
        "Business",
        "service count",
        f"number of services not in <0, {MAX_SERVICE_COUNT}> range",
    ),
    "owners_email": NOTIFICATION_FORMAT(
        "Business", "owners email", EMAIL_REGEX["description"]
    ),
}


def _generate_parameters(
    name: str | None = None,
    description: str | None = None,
    address: Address | None = None,
    business_type: str | None = None,
    service_count: int | None = None,
    owners_email: str | None = None,
) -> tuple[BusinessDict, str]:
    attributes: BusinessDict = {}
    errors = []
    if name is not None:
        attributes["name"] = name
        errors.append(_business_fields_mapper["name"])
    if description is not None:
        attributes["description"] = description
        errors.append(_business_fields_mapper["description"])
    if address is not None:
        attributes["address"] = address
        errors.extend(
            [
                NOTIFICATION_FORMAT(n.model, n.field, n.message)
                for n in address.notifications
            ]
        )
    if business_type is not None:
        attributes["business_type"] = business_type
        errors.append(_business_fields_mapper["business_type"](business_type))
    if service_count is not None:
        attributes["service_count"] = service_count
        errors.append(_business_fields_mapper["service_count"])
    if owners_email is not None:
        attributes["owners_email"] = owners_email
        errors.append(_business_fields_mapper["owners_email"])

    return attributes, VALIDATION_ERROR_DESCRIPTION_FORMAT(errors)


def _generate_edit_test_cases() -> list[tuple[BusinessDict, str]]:
    return [
        _generate_parameters(name="a"),
        _generate_parameters(name="a" * 101),
        _generate_parameters(name="name$"),
        _generate_parameters(description="a"),
        _generate_parameters(description="a" * 2001),
        _generate_parameters(description="description "),
        _generate_parameters(name=" invalid", description="invalid "),
        _generate_parameters(address=AddressFactory.build(name=" invalid")),
        _generate_parameters(address=AddressFactory.build(latitude=91, longitude=181)),
        _generate_parameters(business_type="invalid"),
    ]


@pytest.mark.parametrize(
    "attributes, expected_description",
    _generate_edit_test_cases()
    + [
        _generate_parameters(service_count=-1),
        _generate_parameters(service_count=MAX_SERVICE_COUNT + 1),
        _generate_parameters(owners_email="invalid-email"),
        _generate_parameters(owners_email="user@domain"),
        _generate_parameters(
            name="$name",
            description="a" * 3000,
            address=AddressFactory.build(name="", latitude=100, longitude=-300),
            business_type="...",
            service_count=MAX_SERVICE_COUNT + 1,
            owners_email="email@domain",
        ),
    ],
)
def test_invalid_attributes_raise_properly_described_exceptions(
    business_factory: type[BusinessFactory],
    attributes: BusinessDict,
    expected_description: str,
) -> None:
    with pytest.raises(DomainValidationError) as e:
        business_factory.build(**attributes)
    assert e.value.description == expected_description


@pytest.mark.parametrize(
    "business__name, business__description, business__service_count",
    [("aa", "dd", 0), ("a" * 100, "d" * 2000, MAX_SERVICE_COUNT)],
)
def test_valid_object_on_boundaries_has_no_notifications(business: Business) -> None:
    assert business.is_valid()


def test_valid_object_has_no_notifications(business: Business) -> None:
    assert business.is_valid()


def _get_business_edit_attributes(business: Business) -> BusinessEditDict:
    return {
        "name": business.name,
        "description": business.description,
        "address": business.address,
        "business_type": business.business_type,
    }


def _get_business_register_attributes(business: Business) -> BusinessRegisterDict:
    return BusinessRegisterDict(
        **_get_business_edit_attributes(business), owners_email=business.owners_email
    )


def _get_business_attributes(business: Business) -> BusinessDict:
    return BusinessDict(
        **_get_business_register_attributes(business),
        service_count=business.service_count,
    )


def test_register_returns_business_instance_with_own_id_and_service_count_0(
    business: Business,
) -> None:
    business_attributes = _get_business_register_attributes(business)

    business_registered = Business.register(**business_attributes)
    business_registered_attributes = _get_business_register_attributes(
        business_registered
    )

    assert business_attributes == business_registered_attributes
    assert business.id != business_registered.id
    assert business_registered.service_count == 0


@pytest.mark.parametrize(
    "attributes, expected_description",
    _generate_edit_test_cases()
    + [
        (
            {"name": "$invalid", "description": "valid"},
            VALIDATION_ERROR_DESCRIPTION_FORMAT([_business_fields_mapper["name"]]),
        )
    ],
)
def test_edit_with_invalid_attributes_raise_properly_described_exceptions_without_changing_object(
    business: Business, attributes: BusinessEditDict, expected_description: str
) -> None:
    business_original_attributes = _get_business_edit_attributes(business)
    with pytest.raises(DomainValidationError) as e:
        business.edit(**attributes)
    assert e.value.description == expected_description
    assert _get_business_edit_attributes(business) == business_original_attributes
    assert business.is_valid()


@pytest.mark.parametrize(
    "attributes",
    [
        BusinessEditDict(name="valid-name", description="desc"),
        BusinessEditDict(
            address=AddressFactory.build(name="new name 123"),
            business_type="barber_shop",
        ),
        {},
    ],
)
def test_edit_with_valid_attributes_add_no_notifications_and_change_only_them(
    business_factory: type[BusinessFactory], attributes: BusinessEditDict
) -> None:
    business = business_factory.build()
    business_original_attributes = _get_business_edit_attributes(business)
    business.edit(**attributes)
    expected_attributes: BusinessEditDict = {
        **business_original_attributes,
        **attributes,
    }

    assert _get_business_edit_attributes(business) == expected_attributes
    assert business.is_valid()


def test_increase_service_count_over_max_count_raises_properly_described_exception_without_changing_object(
    business_factory: type[BusinessFactory],
) -> None:
    business = business_factory.build(service_count=MAX_SERVICE_COUNT)
    with pytest.raises(DomainValidationError) as e:
        business.increase_service_count()
    assert e.value.description == VALIDATION_ERROR_DESCRIPTION_FORMAT(
        [_business_fields_mapper["service_count"]]
    )
    assert business.service_count == MAX_SERVICE_COUNT
    assert business.is_valid()


def test_increase_service_count_add_one_when_under_limit(
    business_factory: type[BusinessFactory],
) -> None:
    business = business_factory.build(service_count=MAX_SERVICE_COUNT - 1)
    business.increase_service_count()
    assert business.service_count == MAX_SERVICE_COUNT
    assert business.is_valid()
