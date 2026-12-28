from chapter_02.step_store import StepStore
from chapter_03.memories import Memories
from chapter_10.launch_check import missing_indexes


def test_an_empty_database_is_not_ready(db):
    assert len(missing_indexes(db)) == 2


def test_an_index_without_its_rule_does_not_count(db):
    db.run_steps.create_index([("run_id", 1), ("number", 1)])  # the right fields, but not unique
    db.memories.create_index("expires_at")  # the right field, but nothing expires
    assert len(missing_indexes(db)) == 2


def test_a_prepared_database_is_ready(db):
    StepStore(db).create_indexes()
    Memories(db.memories, "north").prepare()
    assert missing_indexes(db) == []
