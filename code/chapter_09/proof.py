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
