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
