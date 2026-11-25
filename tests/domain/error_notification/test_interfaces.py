import pytest

from app.domain.constants import VALIDATION_ERROR_DESCRIPTION_FORMAT
from app.domain.error_notification.interfaces import Notifiable
from app.domain.error_notification.models import Notification
from app.domain.exceptions import DomainValidationError
from tests.domain.error_notification.fakes import (
    FakeNotifiableDataclass,
    FakeNotifiableExecutor,
)


def _add_notifications(fake_instance: Notifiable) -> None:
    fake_instance.add_notification(
        Notification(
            model="example_model", field="example_field", message="example_message"
        )
    )
    fake_instance.add_notification(
        Notification(
            model="example_model", field="example_field", message="example_message"
        )
    )


class TestNotifiable:
    def test_notifications_property_initializes_empty_list(self) -> None:
        fake_instance = FakeNotifiableDataclass()
        assert "_notifications" not in fake_instance.__dict__
        n = fake_instance.notifications
        assert "_notifications" in fake_instance.__dict__
        assert n == []

    def test_add_notification_adds_notifications_to_list(self) -> None:
        fake_instance = FakeNotifiableDataclass()
        _add_notifications(fake_instance)
        assert len(fake_instance.notifications) == 2

    def test_clear_notifications_clears_list(self) -> None:
        fake_instance = FakeNotifiableDataclass()
        _add_notifications(fake_instance)
        fake_instance.clear_notifications()
        assert len(fake_instance.notifications) == 0

    def test_absorb_extend_list_by_other_notifications(self) -> None:
        fake_instance1, fake_instance2 = (
            FakeNotifiableDataclass(),
            FakeNotifiableDataclass(),
        )
        _add_notifications(fake_instance2)
        fake_instance1.absorb(fake_instance2)
        assert len(fake_instance1.notifications) == 2
        assert fake_instance1.notifications == fake_instance2.notifications

    def test_is_valid_returns_if_list_is_empty(self) -> None:
        fake_instance = FakeNotifiableDataclass()
        assert fake_instance.is_valid()
        _add_notifications(fake_instance)
        assert not fake_instance.is_valid()


class TestNotifiableExecutor:
    def test_execute_validation_raises_properly_described_exception_only_if_instance_is_not_valid(
        self,
    ) -> None:
        fake_instance = FakeNotifiableExecutor()
        fake_instance.execute_validation()
        _add_notifications(fake_instance)
        notifications = fake_instance.notifications.copy()
        with pytest.raises(DomainValidationError) as e:
            fake_instance.execute_validation()
        assert (
            VALIDATION_ERROR_DESCRIPTION_FORMAT([str(n) for n in notifications])
            == e.value.description
        )

    def test_execute_validation_clears_list(self) -> None:
        fake_instance = FakeNotifiableExecutor()
        _add_notifications(fake_instance)
        with pytest.raises(DomainValidationError):
            fake_instance.execute_validation()
        assert len(fake_instance.notifications) == 0
