"""The safety of this system hangs on a few indexes. If one is missing, nothing fails and nobody notices. So ask."""

NEEDED = [
    ("run_steps", {"key": [("run_id", 1), ("number", 1)], "unique": True}, "two workers can write the same step (chapter 2)"),
    ("memories", {"key": [("expires_at", 1)], "expireAfterSeconds": 0}, "memories are never deleted (chapter 3)"),
]


def missing_indexes(db):
    problems = []
    for collection, needed, consequence in NEEDED:
        existing = db[collection].index_information().values()
        if not any(all(index.get(name) == value for name, value in needed.items()) for index in existing):
            problems.append(f"{collection}: {consequence}")
    return problems
