# Chapter 3 programs: what to keep, what to forget

Mira told the agent last spring that she is allergic to latex. The agent wrote it down, and later it wrote a summary of what it knows about her. In autumn Mira asks for the note to be deleted. The note is deleted. A week later the agent offers her latex-free gloves "because of your allergy". It knows it from the summary.

## Memories that know when they end

`code/chapter_03/memories.py`:

```python
"""What the agent keeps about a customer, and how it goes away again."""
from datetime import datetime, timedelta, timezone


class Memories:
    def __init__(self, collection):
        self.collection = collection

    def prepare(self):
        # 0 seconds after the date in the field. MongoDB looks about once a minute, so a dead memory can still lie there.
        self.collection.create_index("expires_at", expireAfterSeconds=0)
        self.collection.create_index([("customer_id", 1), ("created_at", -1)])

    def remember(self, customer_id, text, keep_for: timedelta | None, derived_from=(), now=None):
        """keep_for=None keeps it until somebody deletes it. Say so on purpose, there is no default."""
        now = now or datetime.now(timezone.utc)
        return self.collection.insert_one({
            "customer_id": customer_id,
            "text": text,
            "created_at": now,
            "expires_at": now + keep_for if keep_for else None,
            "derived_from": list(derived_from),
        }).inserted_id

    def recall(self, customer_id, limit=20, now=None):
        """Asks for living memories only. It does not rely on the clean-up."""
        now = now or datetime.now(timezone.utc)
        living = {"customer_id": customer_id, "$or": [{"expires_at": None}, {"expires_at": {"$gt": now}}]}
        return [memory["text"] for memory in self.collection.find(living).sort("created_at", -1).limit(limit)]

    def forget(self, memory_id):
        """A summary made from this memory still contains it. So it goes too, and what was made from the summary."""
        for summary in list(self.collection.find({"derived_from": memory_id}, {"_id": 1})):
            self.forget(summary["_id"])
        self.collection.delete_one({"_id": memory_id})

    def forget_customer(self, customer_id):
        return self.collection.delete_many({"customer_id": customer_id}).deleted_count
```

Four decisions are in this small class:

1. **Whoever saves a memory must say how long it lives.** `keep_for` has no default. `None` means "until somebody deletes it", and it has to be written out.
2. **The database deletes, but the program does not rely on it.** An index with an expiry removes dead documents in the background. Until then they are still there. So `recall` asks only for memories that are alive at this moment.
3. **A summary remembers what it was made from.** `derived_from` holds the ids of its sources.
4. **`forget` follows that trail.** It removes the memory, every summary made from it, and every summary made from those.

`forget_customer` removes everything about one customer in one call.

## What we tested

- A memory whose time is over is not recalled, although it is still in the collection.
- One customer never sees the memories of another.
- Mira's allergy is forgotten: the note, the summary made from it and the short profile made from the summary are gone. Her city bike is still known.
- Forgetting Mira leaves Jon's memories alone.
- MongoDB removes an expired memory by itself, without any program of ours.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.

On both versions the expired memory was gone 37 seconds after it was written. It had been given one second to live. The clean-up comes round about once a minute, so your number will differ.
