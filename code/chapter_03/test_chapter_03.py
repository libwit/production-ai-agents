from datetime import datetime, timedelta, timezone

import pytest

from chapter_03.memories import Memories
from conftest import needs_mongodb, wait_until

NOW = datetime.now(timezone.utc)
A_WEEK = timedelta(days=7)


@pytest.fixture
def memories(db):
    memories = Memories(db.memories)
    memories.prepare()
    return memories


def test_a_dead_memory_is_not_recalled_even_if_it_is_still_there(memories):
    memories.remember("mira", "waits for a chain", keep_for=A_WEEK, now=NOW)
    memories.remember("mira", "rides a city bike", keep_for=None, now=NOW - timedelta(days=1))
    assert memories.recall("mira", now=NOW) == ["waits for a chain", "rides a city bike"]
    assert memories.recall("mira", now=NOW + A_WEEK) == ["rides a city bike"]
    assert memories.collection.count_documents({}) == 2  # nobody has cleaned up yet


def test_a_customer_sees_only_their_own_memories(memories):
    memories.remember("mira", "rides a city bike", keep_for=None)
    memories.remember("jon", "rides a race bike", keep_for=None)
    assert memories.recall("jon") == ["rides a race bike"]


def test_forgetting_also_removes_what_was_made_from_it(memories):
    allergy = memories.remember("mira", "is allergic to latex", keep_for=None)
    bike = memories.remember("mira", "rides a city bike", keep_for=None)
    summary = memories.remember("mira", "city bike, latex allergy", keep_for=None, derived_from=[allergy, bike])
    memories.remember("mira", "short profile with allergy", keep_for=None, derived_from=[summary])
    memories.forget(allergy)
    assert memories.recall("mira") == ["rides a city bike"]


def test_forgetting_a_customer_leaves_the_others(memories):
    memories.remember("mira", "rides a city bike", keep_for=None)
    memories.remember("jon", "rides a race bike", keep_for=None)
    assert memories.forget_customer("mira") == 1
    assert memories.recall("mira") == []
    assert memories.recall("jon") == ["rides a race bike"]


@needs_mongodb
def test_mongodb_cleans_up_by_itself(db, memories):
    memories.remember("mira", "waits for a chain", keep_for=timedelta(seconds=1))
    memories.remember("mira", "rides a city bike", keep_for=None)
    seconds = wait_until(lambda: db.memories.count_documents({}) == 1, seconds=180)
    print(f"the clean-up took {seconds:.0f} seconds")
    assert memories.recall("mira") == ["rides a city bike"]
