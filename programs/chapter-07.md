# Chapter 7 programs: agents that wake up

Until now somebody had to start the agent. Now a message from a customer should do it. The first try: every worker looks for new messages each second. On the first busy morning Mira gets three answers from three workers.

## A job belongs to one worker, for a while

`code/chapter_07/jobs.py`:

```python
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
```

`take` finds a free job and marks it as taken in one single step in the database. Two workers can ask at the same moment, and each gets another job.

A worker can die with a job in its hands. So the job is only lent, for one minute here. When the minute is over, the job is free again and `take` gives it to the next worker.

A worker can also be slow and not dead. It comes back after two minutes with a result, but another worker has the job by now. That is what the attempt number is for: `finish` writes only if the number is still the one this worker got. Otherwise it raises `LeaseLost`, and the late result is thrown away.

`add` with the same id twice gives one job.

## Listening instead of asking

`code/chapter_07/follow.py`:

```python
"""Listens to a collection and remembers how far it got."""


def follow(collection, bookmarks, name, handle, stop_after=None):
    """`handle` must be safe to repeat: after a crash between the two lines below, the same change comes again."""
    bookmark = bookmarks.find_one({"_id": name})
    only_new_documents = [{"$match": {"operationType": "insert"}}]
    with collection.watch(only_new_documents, resume_after=bookmark["token"] if bookmark else None) as changes:
        for seen, change in enumerate(changes, start=1):
            handle(change["fullDocument"])
            bookmarks.update_one({"_id": name}, {"$set": {"token": change["_id"]}}, upsert=True)
            if seen == stop_after:
                return
```

`follow` gets each new document from the database as it arrives. After each one it saves a bookmark. After a restart it goes on from the bookmark. Messages that came while nobody listened are not lost, as long as the oplog, the database's own list of changes, still holds the place of the bookmark. Two gaps remain: messages from before the first bookmark, and a pause so long that the place is gone.

There is a small gap between handling a message and saving the bookmark. After a crash in this gap the same message comes again. That is why `handle` must be safe to repeat, and `add` is.

## What we tested

- A job has one worker at a time. The job of a dead worker is free again after its lease.
- A slow worker cannot overwrite the result of the one that took over.
- The same message twice gives one job.
- On a real MongoDB: eight workers share 200 jobs, and each job is taken exactly once.
- On a real MongoDB: the listener stops after the first message, two more arrive, it crashes after handling the second one, and in the end there are exactly three jobs.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.

The listener and the eight workers were tested on the real MongoDB only.
