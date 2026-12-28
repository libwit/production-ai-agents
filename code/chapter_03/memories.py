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
