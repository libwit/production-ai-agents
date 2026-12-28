# Chapter 3 programs: what to keep, what to forget

Mira told the agent last spring that she is allergic to latex. The agent wrote it down, and later it wrote a summary of what it knows about her. In autumn Mira asks for the note to be deleted. The note is deleted. A week later the agent offers her latex-free gloves "because of your allergy". It knows it from the summary.

## Memories that know when they end

`code/chapter_03/memories.py`:

```python
"""What the agent keeps about a customer, and how it goes away again."""
from datetime import datetime, timedelta, timezone


class SourceGone(Exception):
    """A memory was forgotten while its summary was being written. Do not save the summary, write it again."""


def living(now):
    """The clean-up comes about once a minute. Until then a dead memory is still there, so every question must leave it out."""
    return {"$or": [{"expires_at": None}, {"expires_at": {"$gt": now}}]}


class Memories:
    def __init__(self, collection, shop_id):
        self.collection = collection
        self.shop = {"shop_id": shop_id}

    def prepare(self):
        self.collection.create_index("expires_at", expireAfterSeconds=0)  # 0 seconds after the date in the field
        self.collection.create_index([("shop_id", 1), ("customer_id", 1), ("created_at", -1)])

    def remember(self, customer_id, text, keep_for: timedelta | None, derived_from=(), now=None):
        """keep_for=None keeps it until somebody deletes it. Say so on purpose, there is no default.

        A summary never lives longer than the first of the memories it was made from.
        """
        now = now or datetime.now(timezone.utc)
        owner = {**self.shop, "customer_id": customer_id}
        derived_from = list(derived_from)
        sources = list(self.collection.find({**owner, "_id": {"$in": derived_from}, **living(now)}))
        if len(sources) < len(derived_from):
            raise SourceGone(derived_from)
        ends = [source["expires_at"].replace(tzinfo=timezone.utc) for source in sources if source["expires_at"]]
        if keep_for:
            ends.append(now + keep_for)
        return self.collection.insert_one({
            **owner,
            "text": text,
            "created_at": now,
            "expires_at": min(ends, default=None),
            "derived_from": derived_from,
        }).inserted_id

    def recall(self, customer_id, limit=20, now=None):
        now = now or datetime.now(timezone.utc)
        found = self.collection.find({**self.shop, "customer_id": customer_id, **living(now)})
        return [memory["text"] for memory in found.sort("created_at", -1).limit(limit)]

    def forget(self, memory_id):
        """A summary made from this memory still contains it. So it goes too, and what was made from the summary."""
        for summary in list(self.collection.find({**self.shop, "derived_from": memory_id}, {"_id": 1})):
            self.forget(summary["_id"])
        self.collection.delete_one({**self.shop, "_id": memory_id})

    def forget_customer(self, customer_id):
        return self.collection.delete_many({**self.shop, "customer_id": customer_id}).deleted_count
```

Six decisions are in this small class:

1. **Whoever saves a memory must say how long it lives.** `keep_for` has no default. `None` means "until somebody deletes it", and it has to be written out.
2. **The database deletes, but the program does not rely on it.** An index with an expiry removes dead documents in the background. Until then they are still there. So every question leaves out what is dead at this moment. The function `living` says how, and chapter 4 uses it too.
3. **A memory belongs to a customer of one shop.** Two shops can know a Mira each. The shop is part of every question and of every deletion.
4. **A summary remembers what it was made from.** `derived_from` holds the ids of its sources. If one of them is gone by the time the summary is saved, the summary is refused, because it may contain what was just forgotten.
5. **A summary dies with the first of its sources.** If a note ends in a week, a summary that contains it ends in a week at the latest. Otherwise the expired note would live on inside the summary.
6. **`forget` follows the trail too.** It removes the memory, every summary made from it, and every summary made from those.

`forget_customer` removes all memories of one customer in one call. The records of the runs, the jobs and the logs are not part of it. They need their own rule.

## What we tested

- A memory whose time is over is not recalled, although it is still in the collection.
- One customer never sees the memories of another, and forgetting the Mira of the north shop leaves the Mira of the south shop alone.
- Mira's allergy is forgotten: the note, the summary made from it and the short profile made from the summary are gone. Her city bike is still known.
- A summary of something that was forgotten in the meantime is refused, and so is a summary made from another customer's note.
- A summary made from a note with an end and a lasting note is gone when the first one ends, and so is a profile made from that summary.
- Forgetting Mira leaves Jon's memories alone.
- MongoDB removes an expired memory by itself, without any program of ours.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.

In six measurements, three on each version, the expired memory was gone 34 to 39 seconds after it was written. It had been given one second to live. The clean-up comes round about once a minute, so your number will differ.
