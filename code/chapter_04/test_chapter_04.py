from contextlib import nullcontext
from datetime import datetime, timedelta, timezone

import pytest
from pymongo.errors import OperationFailure

from chapter_04.search import find_memories, hybrid_search, indexes
from conftest import needs_mongodb, toy_vector, wait_for_indexes, wait_until

NOW = datetime.now(timezone.utc)
AN_HOUR_AGO = NOW - timedelta(hours=1)


NORTH = {"shop_id": "north"}
MIRA = {"shop_id": "north", "customer_id": "mira"}


def memory(name, text, created_at, shop_id="north", customer_id="mira", expires_at=None):
    return {
        "_id": name, "shop_id": shop_id, "customer_id": customer_id, "text": text,
        "vector": toy_vector(text), "created_at": created_at, "expires_at": expires_at,
    }


class SlowIndex:
    """A collection whose search knows only what was there a while ago."""

    def __init__(self, collection, indexed):
        self.collection = collection
        self.indexed = indexed

    def find(self, *args, **kwargs):
        return self.collection.find(*args, **kwargs)

    def aggregate(self, pipeline):
        return [{"_id": name} for name in self.indexed]


def test_a_new_memory_is_found_before_the_index_knows_it(db):
    db.memories.insert_many([
        memory("old", "chain is worn", AN_HOUR_AGO),
        memory("new", "chain was replaced", NOW),
        memory("dead", "chain is in the post", NOW, expires_at=NOW),
        memory("jon", "chain is new", NOW, customer_id="jon"),
        memory("other shop", "chain is lost", NOW, shop_id="south"),
    ])
    found = find_memories(SlowIndex(db.memories, ["old"]), MIRA, "chain", toy_vector, now=NOW)
    assert [one["_id"] for one in found] == ["new", "old"]


def test_a_memory_found_both_ways_comes_once(db):
    db.memories.insert_one(memory("new", "chain was replaced", NOW))
    found = find_memories(SlowIndex(db.memories, ["new"]), MIRA, "chain", toy_vector, now=NOW)
    assert [one["_id"] for one in found] == ["new"]


def test_both_rankings_are_limited_to_the_scope():
    rankings = hybrid_search(MIRA, "chain", toy_vector("chain"), NOW)[0]["$rankFusion"]["input"]["pipelines"]
    assert rankings["meaning"][0]["$vectorSearch"]["filter"] == MIRA
    assert rankings["words"][0]["$search"]["compound"]["filter"] == [
        {"equals": {"path": "shop_id", "value": "north"}}, {"equals": {"path": "customer_id", "value": "mira"}},
    ]


def joins_rankings(db):
    return db.client.server_info()["versionArray"][:2] >= [8, 2]


@needs_mongodb
def test_from_which_version_mongodb_joins_two_rankings(db):
    """The documentation says 8.0. MongoDB's image for local work refuses it in 8.0 and does it from 8.2 on."""
    db.memories.insert_one({"_id": "one"})
    both = [{"$rankFusion": {"input": {"pipelines": {"up": [{"$sort": {"_id": 1}}], "down": [{"$sort": {"_id": -1}}]}}}}]
    with nullcontext() if joins_rankings(db) else pytest.raises(OperationFailure, match="rankFusion"):
        assert len(list(db.memories.aggregate(both))) == 1


@needs_mongodb
def test_hybrid_search_and_the_gap_on_a_real_database(db):
    if not joins_rankings(db):
        pytest.skip("this MongoDB does not join rankings, see the test above")
    db.memories.insert_many([
        memory("worn", "the chain is worn and must be replaced", AN_HOUR_AGO),
        memory("bell", "the customer wants a louder bell", AN_HOUR_AGO),
        memory("dead", "the chain is worn, says the old note", AN_HOUR_AGO, expires_at=AN_HOUR_AGO),
        memory("jon", "the chain is worn and must be replaced", AN_HOUR_AGO, customer_id="jon"),
        memory("south", "the chain is worn at the other shop", AN_HOUR_AGO, shop_id="south"),
    ])
    db.memories.create_search_indexes(indexes(64))
    wait_for_indexes(db.memories)

    def search(scope, question):
        now = datetime.now(timezone.utc)
        return [one["_id"] for one in db.memories.aggregate(hybrid_search(scope, question, toy_vector(question), now))]

    wait_until(lambda: len(search(NORTH, "chain worn")) == 3)
    assert search(MIRA, "chain worn") == ["worn", "bell"]

    db.memories.insert_one(memory("fresh", "a saddle was ordered", datetime.now(timezone.utc)))
    assert find_memories(db.memories, MIRA, "saddle", toy_vector)[0]["_id"] == "fresh"  # at once
    seconds = wait_until(lambda: "fresh" in search(MIRA, "saddle ordered"))
    print(f"the search index needed {seconds:.2f} seconds to know the new memory")
