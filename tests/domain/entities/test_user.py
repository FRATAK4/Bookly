import pytest

from app.domain.constants import (
    EMAIL_REGEX,
    NOTIFICATION_FORMAT,
    PASSWORD_REGEX,
    PHONE_REGEX,
    USER_NAME_REGEX,
    VALIDATION_ERROR_DESCRIPTION_FORMAT,
)
from app.domain.entities.user import User
from app.domain.exceptions import DomainValidationError, IncorrectPasswordError
from app.domain.value_objects.address import Address
from tests.domain.entities.factories import UserFactory
from tests.domain.entities.typed_dicts import UserDict, UserProfileDict
from tests.domain.value_objects.factories import AddressFactory

_user_fields_mapper = {
    "email": NOTIFICATION_FORMAT("User", "email", EMAIL_REGEX["description"]),
    "phone": NOTIFICATION_FORMAT("User", "phone", PHONE_REGEX["description"]),
    "name": NOTIFICATION_FORMAT("User", "name", USER_NAME_REGEX["description"]),
    "surname": NOTIFICATION_FORMAT("User", "surname", USER_NAME_REGEX["description"]),
    "password": NOTIFICATION_FORMAT("User", "password", PASSWORD_REGEX["description"]),
}


def _generate_parameters(
    email: str | None = None,
    phone: str | None = None,
    name: str | None = None,
    surname: str | None = None,
    password: str | None = None,
    address: Address | None = None,
) -> tuple[UserDict, str]:
    attributes: UserDict = {}
    errors = []
    if email is not None:
        attributes["email"] = email
        errors.append(_user_fields_mapper["email"])
    if phone is not None:
        attributes["phone"] = phone
        errors.append(_user_fields_mapper["phone"])
    if name is not None:
        attributes["name"] = name
        errors.append(_user_fields_mapper["name"])
    if surname is not None:
        attributes["surname"] = surname
        errors.append(_user_fields_mapper["surname"])
    if password is not None:
        attributes["password"] = password
        errors.append(_user_fields_mapper["password"])
    if address is not None:
        attributes["address"] = address
        errors.extend(
            [
                NOTIFICATION_FORMAT(n.model, n.field, n.message)
                for n in address.notifications
            ]
        )

    return attributes, VALIDATION_ERROR_DESCRIPTION_FORMAT(errors)


def _generate_profile_test_cases() -> list[tuple[UserDict, str]]:
    return [
        _generate_parameters(email="invalid-email"),
        _generate_parameters(email="user@domain"),
        _generate_parameters(phone="12345"),
        _generate_parameters(phone="0123456789"),
        _generate_parameters(phone="+48abc123456"),
        _generate_parameters(name="a"),
        _generate_parameters(name="a" * 31),
        _generate_parameters(name="John$"),
        _generate_parameters(surname="b"),
        _generate_parameters(surname="Smith@"),
        _generate_parameters(address=AddressFactory.build(name=" invalid")),
        _generate_parameters(address=AddressFactory.build(latitude=91, longitude=181)),
        _generate_parameters(name="J", surname="S"),
        _generate_parameters(
            email="invalid",
            phone="123",
            name="J",
            surname="S",
            address=AddressFactory.build(name=" invalid", latitude=91, longitude=181),
        ),
    ]


@pytest.mark.parametrize(
    "attributes, expected_description",
    _generate_profile_test_cases()
    + [
        _generate_parameters(password="short1!"),
        _generate_parameters(password="nouppercase1!"),
        _generate_parameters(password="NOLOWERCASE1!"),
        _generate_parameters(password="NoDigits!"),
        _generate_parameters(password="NoSpecial1"),
        _generate_parameters(email="invalid", password="weak"),
        _generate_parameters(
            email="invalid",
            phone="123",
            name="J",
            surname="S",
            password="weak",
            address=AddressFactory.build(name=" invalid", latitude=91, longitude=181),
        ),
    ],
)
def test_invalid_attributes_raise_properly_described_exceptions(
    user_factory: type[UserFactory],
    attributes: dict[str, str | Address],
    expected_description: str,
) -> None:
    with pytest.raises(DomainValidationError) as e:
        user_factory.build(**attributes)
    assert e.value.description == expected_description


@pytest.mark.parametrize(
    "user__phone, user__name, user__surname, user__password",
    [
        ("12345678", "aa", "aa", "$Abcdef1"),
        (f"+{'1' * 15}", "a" * 30, "a" * 30, "#Valid12345"),
    ],
)
def test_valid_object_on_boundaries_has_no_notifications(user: User) -> None:
    assert user.is_valid()


def test_valid_object_has_no_notifications(user: User) -> None:
    assert user.is_valid()


def _get_user_profile_attributes(user: User) -> UserProfileDict:
    return {
        "email": user.email,
        "phone": user.phone,
        "name": user.name,
        "surname": user.surname,
        "address": user.address,
    }


def _get_user_attributes(user: User) -> UserDict:
    return UserDict(**_get_user_profile_attributes(user), password=user.password)


def test_register_returns_user_instance_with_own_id(user: User) -> None:
    user_attributes = _get_user_attributes(user)

    user_registered = User.register(**user_attributes)
    user_registered_attributes = _get_user_attributes(user_registered)

    assert user_attributes == user_registered_attributes
    assert user.id != user_registered.id


@pytest.mark.parametrize(
    "attributes, expected_description",
    _generate_profile_test_cases()
    + [
        (
            {"name": "validname", "phone": "123"},
            VALIDATION_ERROR_DESCRIPTION_FORMAT([_user_fields_mapper["phone"]]),
        )
    ],
)
def test_edit_profile_with_invalid_attributes_raise_properly_described_exceptions_without_changing_object(
    user: User, attributes: UserProfileDict, expected_description: str
) -> None:
    user_original_attributes = _get_user_profile_attributes(user)
    with pytest.raises(DomainValidationError) as e:
        user.edit_profile(**attributes)
    assert e.value.description == expected_description
    assert _get_user_profile_attributes(user) == user_original_attributes
    assert user.is_valid()


@pytest.mark.parametrize(
    "attributes",
    [
        {
            "email": "valid-email@gmail.com",
            "phone": "+48123456789",
            "surname": "validsurname",
        },
        {
            "name": "validname",
            "address": AddressFactory.build(
                name="valid address name", latitude=0, longitude=0
            ),
        },
        {},
    ],
)
def test_edit_profile_with_valid_attributes_add_no_notifications_and_change_only_them(
    user_factory: type[UserFactory], attributes: UserProfileDict
) -> None:
    user = user_factory.build()
    user_original_attributes = _get_user_profile_attributes(user)
    user.edit_profile(**attributes)
    expected_attributes: UserProfileDict = {**user_original_attributes, **attributes}

    assert _get_user_profile_attributes(user) == expected_attributes
    assert user.is_valid()


def test_change_password_with_incorrect_old_password_raises_exception_without_changing_object(
    user: User,
) -> None:
    original_password = user.password
    with pytest.raises(IncorrectPasswordError) as e:
        user.change_password(old="Wrong-password1", new="New-password1")
    assert e.value.description == "Wrong-password1 is incorrect"
    assert user.password == original_password
    assert user.is_valid()


@pytest.mark.parametrize(
    "new_password",
    ["short1!", "nouppercase1!", "NOLOWERCASE1!", "NoDigits!", "NoSpecial1"],
)
def test_change_password_with_invalid_new_password_raises_properly_described_exception_without_changing_object(
    user: User, new_password: str
) -> None:
    original_password = user.password
    with pytest.raises(DomainValidationError) as e:
        user.change_password(old=user.password, new=new_password)
    assert e.value.description == VALIDATION_ERROR_DESCRIPTION_FORMAT(
        [_user_fields_mapper["password"]]
    )
    assert user.password == original_password
    assert user.is_valid()


def test_change_password_with_valid_passwords_changes_password(user: User) -> None:
    user.change_password(old=user.password, new="New-password1")
    assert user.password == "New-password1"
    assert user.is_valid()
