import pytest

from tests.application.use_cases.typed_dicts import FakeDatabaseDict


@pytest.fixture
def fake_db() -> FakeDatabaseDict:
    return FakeDatabaseDict(
        available_dates=set(), businesses=set(), services=set(), users=set()
    )
