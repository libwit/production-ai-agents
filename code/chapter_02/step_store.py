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
