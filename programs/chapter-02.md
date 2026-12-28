# Chapter 2 programs: one run, one record

Werkbank's agent has learned to read web pages and long repair manuals. Each result goes into the record of the run. One afternoon a run stops in the middle, and every new attempt fails at the same step. The document is full.

## How long until it is full?

`code/chapter_02/growth.py`:

```python
"""How long can a run get before its single document is full?"""
from bson import encode

LIMIT = 16 * 1024 * 1024  # bytes in one document


def steps_until_full(step):
    sample = 1000
    bytes_per_step = len(encode({"steps": [step] * sample})) / sample
    return int(LIMIT / bytes_per_step)
```

The program asks the driver how many bytes a step really needs and divides the limit by that number. Our results for a step that holds one text:

| Characters in the result | Steps until the document is full |
|---|---|
| 200 | 70,224 |
| 1,000 | 16,148 |
| 10,000 | 1,671 |
| 100,000 | 167 |

So the size of one result decides, not the number of steps. An agent that reads short database answers may never reach the limit. An agent that keeps whole web pages reaches it after some 170 of them. The numbers are for plain English letters; other alphabets need more bytes for each character.

## One small document for the run, one for each step

`code/chapter_02/step_store.py`:

```python
"""One small document for the run, one for each step. It offers the same methods as chapter 1, so the agent stays as it is."""
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from chapter_01.runs import StepAlreadyWritten

STEP_RULES = {"$jsonSchema": {
    "required": ["run_id", "number", "kind"],
    "properties": {
        "number": {"bsonType": "int", "minimum": 0},
        "kind": {"enum": ["request", "call", "result", "answer"]},
    },
}}


class StepStore:
    def __init__(self, db):
        self.db = db
        self.runs = db.runs
        self.run_steps = db.run_steps

    def prepare(self):
        self.db.create_collection("run_steps", validator=STEP_RULES)
        self.create_indexes()

    def create_indexes(self):
        # Step 7 of a run can exist only once. This replaces the count that chapter 1 checked.
        self.run_steps.create_index([("run_id", 1), ("number", 1)], unique=True)

    def start(self, run_id, question):
        self.runs.update_one(
            {"_id": run_id},
            {"$setOnInsert": {"done": False, "started_at": datetime.now(timezone.utc)}},
            upsert=True,
        )
        self.run_steps.update_one(
            {"run_id": run_id, "number": 0},
            {"$setOnInsert": {"kind": "request", "text": question}},
            upsert=True,
        )

    def steps(self, run_id):
        return list(self.run_steps.find({"run_id": run_id}, {"_id": 0, "run_id": 0, "number": 0}).sort("number", 1))

    def append(self, run_id, known_steps, step):
        try:
            self.run_steps.insert_one({"run_id": run_id, "number": known_steps, **step})
        except DuplicateKeyError:
            raise StepAlreadyWritten(run_id) from None
        if step["kind"] == "answer":
            self.close(run_id)

    def close(self, run_id):
        self.runs.update_one({"_id": run_id}, {"$set": {"done": True}})

    def unfinished(self):
        """The answer and the word "done" are two writes now, so a crash can fall between them. This closes the gap."""
        open_runs = [run["_id"] for run in self.runs.find({"done": False}, {"_id": 1})]
        answered = self.run_steps.distinct("run_id", {"run_id": {"$in": open_runs}, "kind": "answer"})
        for run_id in answered:
            self.close(run_id)
        return [run_id for run_id in open_runs if run_id not in answered]
```

`StepStore` has the same methods as the class `Runs` from chapter 1. So the agent does not change at all: `work` gets another object and does not notice.

What takes the place of the count from chapter 1 is a unique index on the pair of run and step number. Step 7 of a run can exist only once. If two processes want to write it, the database refuses the second one, and the program turns that into the same `StepAlreadyWritten`.

The rules in `STEP_RULES` are checked by the database. By default it refuses a step without a kind, or with a kind nobody knows, whichever program sends it.

## The price of splitting

In chapter 1 the answer and the word "done" were one update. Now they are two writes in two collections, and a crash can fall between them. The run then looks unfinished although it has an answer. We do not prevent this. We repair it: `unfinished` first looks for open runs that already have an answer, and closes them.

## What we tested

- The agent of chapter 1 is stopped in each of its 20 moments, this time with `StepStore`. The results are the same as before: never a second order.
- Two processes cannot write the same step.
- A run that died between the answer and the word "done" is closed by the next look at unfinished runs.
- The database refuses a step of an unknown kind.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.

The refusal of an unknown kind was tested on the real MongoDB only, because the stand-in does not check such rules.
