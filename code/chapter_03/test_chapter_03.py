from datetime import datetime, timedelta, timezone

import pytest

from chapter_03.memories import Memories, SourceGone
from conftest import needs_mongodb, wait_until

NOW = datetime.now(timezone.utc)
A_WEEK = timedelta(days=7)


@pytest.fixture
def memories(db):
    memories = Memories(db.memories, "north")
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


def test_a_summary_of_something_forgotten_is_refused(memories):
    allergy = memories.remember("mira", "is allergic to latex", keep_for=None)
    jons = memories.remember("jon", "rides a race bike", keep_for=None)
    memories.forget(allergy)  # while a model is still writing the summary
    for source in [allergy, jons]:
        with pytest.raises(SourceGone):
            memories.remember("mira", "a summary", keep_for=None, derived_from=[source])


def test_two_shops_can_know_a_mira_each(db, memories):
    south = Memories(db.memories, "south")
    note = south.remember("mira", "owes 400 euros", keep_for=None)
    memories.remember("mira", "rides a city bike", keep_for=None)
    memories.forget(note)
    assert memories.recall("mira") == ["rides a city bike"]
    assert memories.forget_customer("mira") == 1
    assert south.recall("mira") == ["owes 400 euros"]


def test_a_summary_dies_with_the_first_of_its_sources(memories):
    waits = memories.remember("mira", "waits for a chain", keep_for=A_WEEK, now=NOW)
    bike = memories.remember("mira", "rides a city bike", keep_for=None, now=NOW)
    summary = memories.remember("mira", "city bike, waits for a chain", keep_for=None, derived_from=[waits, bike], now=NOW)
    memories.remember("mira", "short profile", keep_for=2 * A_WEEK, derived_from=[summary], now=NOW)
    assert len(memories.recall("mira", now=NOW)) == 4
    assert memories.recall("mira", now=NOW + A_WEEK) == ["rides a city bike"]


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
