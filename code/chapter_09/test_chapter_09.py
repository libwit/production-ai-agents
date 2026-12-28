from chapter_09.proof import Traces, hit_rate, misses
from conftest import needs_mongodb

CASES = [
    {"question": "What is wrong with the city bike?", "expected": "worn chain"},
    {"question": "What did Mira order?", "expected": "order 7"},
    {"question": "Is she allergic to something?", "expected": "latex"},
    {"question": "When does she pick it up?", "expected": "friday"},
]


def finds(*known):
    return lambda question: known


def test_the_hit_rate_counts_questions_with_the_right_memory():
    assert hit_rate(finds("worn chain", "order 7", "latex"), CASES) == 0.75
    assert misses(finds("worn chain", "order 7", "latex"), CASES) == ["When does she pick it up?"]


def add_two_versions(traces):
    traces.add("r1", "old", "decide", tokens=10_000, price_per_million=1.0)
    traces.add("r1", "old", "answer", tokens=10_000, price_per_million=1.0)
    traces.add("r2", "old", "decide", tokens=40_000, price_per_million=1.0)
    traces.add("r3", "new", "decide", tokens=6_000, price_per_million=1.0)


EXPECTED = {"old": {"usd": 0.03, "runs": 2}, "new": {"usd": 0.006, "runs": 1}}  # (0.02 + 0.04) / 2


def test_the_cost_is_added_up_per_run_first(db):
    traces = Traces(db)
    add_two_versions(traces)
    assert traces.cost_per_run() == EXPECTED


@needs_mongodb
def test_the_same_in_a_time_series_collection(db):
    traces = Traces(db)
    traces.prepare()
    add_two_versions(traces)
    assert traces.cost_per_run() == EXPECTED
    assert db.command("listCollections", filter={"name": "traces"})["cursor"]["firstBatch"][0]["type"] == "timeseries"
