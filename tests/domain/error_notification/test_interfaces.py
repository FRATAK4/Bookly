from app.domain.error_notification.models import Notification
from tests.domain.error_notification.fakes import FakeNotifiableDataclass


def _add_notifications(fake_instance: FakeNotifiableDataclass) -> None:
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
