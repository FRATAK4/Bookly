from uuid import uuid4

from tests.domain.entities.fakes import FakeEntity, FakeOtherEntity


def test_eq_returns_not_implemented_for_other_type() -> None:
    entity = FakeEntity(uuid4(), 0)
    other_entity = FakeOtherEntity(uuid4())
    assert entity.__eq__(other_entity) is NotImplemented


def test_eq_returns_if_ids_are_the_same() -> None:
    id_ = uuid4()
    entity1, entity2 = FakeEntity(id_, 1), FakeEntity(id_, 2)
    assert entity1 == entity2

    entity1, entity2 = FakeEntity(uuid4(), 2), FakeEntity(uuid4(), 2)
    assert not entity1 == entity2


def test_hash_is_equal_for_two_same_type_entities_with_same_id() -> None:
    id_ = uuid4()
    entity1, entity2 = FakeEntity(id_, 1), FakeEntity(id_, 2)
    assert entity1.__hash__() == entity2.__hash__()


def test_hash_is_not_equal_for_different_type_entities_with_same_id() -> None:
    id_ = uuid4()
    entity1, entity2 = FakeEntity(id_, 1), FakeOtherEntity(id_)
    assert entity1.__hash__() != entity2.__hash__()
