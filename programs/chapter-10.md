# Chapter 10 programs: going live

On launch day everything works. Three weeks later somebody finds that no memory has ever been deleted. The index that does it was created on the developer's computer and never on the real system. Nothing failed. Nothing was logged.

## Ask the database

`code/chapter_10/launch_check.py`:

```python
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
```

Two indexes in this book are more than a way to be faster. They are rules. One makes sure that a step exists only once, the other lets memories end. If they are missing, no program stops and no test on the developer's computer turns red. So the check asks the real database and names the consequence in plain words.

It compares the fields **and** the rule. An index on the right fields that is not unique counts as missing.

Run it at the end of each release and stop the release if the list is not empty.

## What we tested

- An empty database is missing both.
- An index with the right fields and without its rule counts as missing.
- A database that was prepared by the programs of chapters 2 and 3 is ready.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.
