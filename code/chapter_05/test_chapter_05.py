import json
import random
import subprocess
import time
from pathlib import Path

import pytest

from chapter_05.indexes import atlas_makes_the_vectors, you_bring_the_vectors
from chapter_05.measure import estimator_input, measure
from chapter_05.recall import average_recall, recall
from chapter_05.save_text import save_text
from conftest import needs_mongodb

ESTIMATOR = Path(__file__).parents[2] / "skills/embedding-cost-estimator/scripts/estimate.mjs"


MEASURED = {"documents": 2, "average_characters": 200, "longest_characters_in_sample": 300}


class PaidService:
    """Stands in for the embedding service and counts what would be on the bill."""

    def __init__(self):
        self.calls = 0

    def embed(self, text, model):
        self.calls += 1
        return [float(len(text)), float(len(model))]


@pytest.fixture
def notes(db):
    db.notes.insert_many([{"text": "a" * 100}, {"text": "b" * 300}, {"text": None}, {"photo": "chain.jpg"}])
    return db.notes


@needs_mongodb  # the stand-in cannot count characters
def test_only_real_texts_are_measured(notes):
    assert measure(notes, "text") == MEASURED
    with pytest.raises(ValueError, match="no text found"):
        measure(notes, "txet")


def test_from_the_measurement_to_the_estimator(tmp_path):
    numbers = estimator_input(MEASURED, characters_per_token=4, queries_per_month=1000, tokens_per_query=20)
    assert numbers["tokens_per_document"] == 50
    file = tmp_path / "input.json"
    file.write_text(json.dumps(numbers))
    result = json.loads(subprocess.run(["node", ESTIMATOR, file, "--json"], capture_output=True, check=True).stdout)
    assert result["tokens"] == {"build": 100, "changes_per_month": 0, "queries_per_month": 20_000}


def test_the_same_words_are_paid_once(db):
    service = PaidService()
    assert save_text(db.notes, "n1", "chain is worn", "voyage-4", service.embed)
    assert not save_text(db.notes, "n1", "chain is worn", "voyage-4", service.embed)
    assert service.calls == 1


def test_new_words_or_another_model_are_paid_again(db):
    service = PaidService()
    save_text(db.notes, "n1", "chain is worn", "voyage-4", service.embed)
    save_text(db.notes, "n1", "chain is new", "voyage-4", service.embed)
    save_text(db.notes, "n1", "chain is new", "voyage-4-lite", service.embed)
    assert service.calls == 3
    saved = db.notes.find_one({"_id": "n1"})
    assert (saved["text"], saved["vector"]) == ("chain is new", [12.0, 13.0])


def test_recall_is_the_share_of_the_truth():
    assert recall(["a", "b", "x"], ["a", "b", "c", "d"]) == 0.5
    assert recall(["d", "c", "b", "a"], ["a", "b", "c", "d"]) == 1  # the order does not count


def test_both_indexes_name_their_quantization():
    """A comparison with the documentation as read on 28 December 2026, not a run."""
    [automatic] = atlas_makes_the_vectors("notes", "text").document["definition"]["fields"]
    [own] = you_bring_the_vectors("notes", "vector", 1024).document["definition"]["fields"]
    assert automatic["type"] == "autoEmbed" and automatic["quantization"] == "scalar"
    assert own["type"] == "vector" and own["quantization"] == "none"


@needs_mongodb
def test_smaller_vectors_can_be_searched_and_measured(db):
    """Needs a MongoDB with vector search. Random vectors show that it runs. They say nothing about your texts."""
    chance = random.Random(5)
    vectors = [[chance.gauss(0, 1) for _ in range(256)] for _ in range(2000)]
    db.notes.insert_many([{"_id": number, "vector": vector} for number, vector in enumerate(vectors)])
    kinds = ["none", "scalar", "binary"]
    db.notes.create_search_indexes([you_bring_the_vectors(kind, "vector", 256, quantization=kind) for kind in kinds])

    waits_until = time.monotonic() + 120
    while not all(index["queryable"] for index in db.notes.list_search_indexes()):
        assert time.monotonic() < waits_until, "the indexes were not ready after two minutes"
        time.sleep(1)

    results = {kind: average_recall(db.notes, kind, "vector", vectors[:20]) for kind in kinds}
    print(results)
    assert all(0 < share <= 1 for share in results.values())
