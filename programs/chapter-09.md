# Chapter 9 programs: proof, not feelings

"The new version feels better." Two people say so in the meeting, and one says the opposite. Nobody can check it, because nobody wrote down what "better" means.

## Two numbers

`code/chapter_09/proof.py`:

```python
"""Two numbers for every version of the agent: how often it finds the right thing, and what a run costs."""
from datetime import datetime, timezone


def hit_rate(search, cases):
    """`cases` are real questions with the memory that should be found. Write them before you change the search."""
    hits = [case["expected"] in search(case["question"]) for case in cases]
    return sum(hits) / len(hits)


def misses(search, cases):
    return [case["question"] for case in cases if case["expected"] not in search(case["question"])]


class Traces:
    def __init__(self, db):
        self.db = db

    def prepare(self, keep_days=90):
        self.db.create_collection(
            "traces",
            timeseries={"timeField": "at", "metaField": "run", "granularity": "seconds"},
            expireAfterSeconds=keep_days * 24 * 60 * 60,
        )

    def add(self, run_id, version, step, tokens, price_per_million):
        self.db.traces.insert_one({
            "at": datetime.now(timezone.utc),
            "run": {"id": run_id, "version": version},
            "step": step,
            "usd": tokens * price_per_million / 1_000_000,
        })

    def cost_per_run(self):
        """Average cost of a run, for each version."""
        rows = self.db.traces.aggregate([
            {"$group": {"_id": "$run", "usd": {"$sum": "$usd"}}},
            {"$group": {"_id": "$_id.version", "usd": {"$avg": "$usd"}, "runs": {"$sum": 1}}},
        ])
        return {row["_id"]: {"usd": round(row["usd"], 6), "runs": row["runs"]} for row in rows}
```

**Does it find the right thing?** `hit_rate` takes a list of real questions, each with the memory that should be found, and counts how often it is found. `misses` gives the questions that failed. That list is more useful than the number, because it shows what to repair.

**What does a run cost?** `Traces` writes one line for each step: when, which run, which version of the agent, which step, how many dollars. `cost_per_run` first adds up the steps of each run and then takes the average for each version. The other order, an average over all steps, would make an agent look cheaper that needs more steps.

The lines go into a time series collection, a kind of collection made for measurements over time, and they expire after 90 days.

For the quality of the vector search itself, chapter 5 has a program that compares the fast search with the exact one.

## What we tested

- With three of four questions answered, the hit rate is 0.75, and the missing question is named.
- Two versions, three runs: the cost is added up for each run first. The old version costs $0.03 a run on average, the new one $0.006. The numbers are invented for the test.
- On a real MongoDB the same works in a time series collection.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.

The time series collection was tested on the real MongoDB only.
