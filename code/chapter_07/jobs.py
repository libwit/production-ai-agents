"""Work that starts by itself and is done by exactly one worker at a time."""
from datetime import datetime, timedelta, timezone

from pymongo import ReturnDocument

LONG_AGO = datetime(2000, 1, 1, tzinfo=timezone.utc)


class LeaseLost(Exception):
    """Somebody else has the job now. Throw your result away."""


class Jobs:
    def __init__(self, collection):
        self.collection = collection

    def add(self, job_id, task):
        """The same event can arrive twice. The same id gives one job."""
        self.collection.update_one(
            {"_id": job_id},
            {"$setOnInsert": {"task": task, "done": False, "leased_until": LONG_AGO, "attempt": 0}},
            upsert=True,
        )

    def take(self, lease=timedelta(minutes=1), now=None):
        """Finds a free job and marks it in one move, so two workers never get the same one. A dead worker's lease runs out."""
        now = now or datetime.now(timezone.utc)
        return self.collection.find_one_and_update(
            {"done": False, "leased_until": {"$lte": now}},
            {"$set": {"leased_until": now + lease}, "$inc": {"attempt": 1}},
            sort=[("leased_until", 1)],
            return_document=ReturnDocument.AFTER,
        )

    def finish(self, job, result):
        """The attempt number is the proof that the job is still ours."""
        closed = self.collection.update_one(
            {"_id": job["_id"], "attempt": job["attempt"], "done": False},
            {"$set": {"done": True, "result": result}},
        )
        if closed.matched_count == 0:
            raise LeaseLost(job["_id"])
