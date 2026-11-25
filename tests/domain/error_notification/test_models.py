from app.domain.constants import NOTIFICATION_FORMAT
from app.domain.error_notification.models import Notification


def test_str_dunder_method_returns_domain_notification_format() -> None:
    model, field, message = "example_model", "example_field", "example_message"

    notification = Notification(model, field, message)

    assert str(notification) == NOTIFICATION_FORMAT(model, field, message)
