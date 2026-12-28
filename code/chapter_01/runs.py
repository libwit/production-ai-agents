"""The record of a run: one document per run, with every step inside it."""
from datetime import datetime, timezone


class StepAlreadyWritten(Exception):
    """Somebody else has gone on with this run. Load it again before you do anything."""


class Runs:
    def __init__(self, collection):
        self.collection = collection

    def start(self, run_id, question):
        """Starting the same run twice changes nothing. Use an id that comes with the request, not a new one."""
        self.collection.update_one(
            {"_id": run_id},
            {"$setOnInsert": {
                "steps": [{"kind": "request", "text": question}],
                "done": False,
                "started_at": datetime.now(timezone.utc),
            }},
            upsert=True,
        )

    def steps(self, run_id):
        return self.collection.find_one({"_id": run_id})["steps"]

    def append(self, run_id, known_steps, step):
        """Adds a step, but only if the record still has as many steps as we know."""
        result = self.collection.update_one(
            {"_id": run_id, "steps": {"$size": known_steps}},
            {"$push": {"steps": step}, "$set": {"done": step["kind"] == "answer"}},
        )
        if result.matched_count == 0:
            raise StepAlreadyWritten(run_id)

    def unfinished(self):
        return [run["_id"] for run in self.collection.find({"done": False}, {"_id": 1})]
