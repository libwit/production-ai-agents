"""Actions that can be repeated without doing harm."""
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError

from chapter_01.shop import Tool


class Supplier:
    """Another company's system. It takes a key with each order, and the same key never gives a second order."""

    def __init__(self, orders):
        self.orders = orders

    def order(self, key, part):
        try:
            self.orders.insert_one({"_id": key, "part": part, "ordered_at": datetime.now(timezone.utc)})
        except DuplicateKeyError:
            pass  # we have asked for this before
        return f"{self.orders.find_one({'_id': key})['part']} ordered"


def with_order_key(model, run_id):
    """Adds a key to each order the model decides. The agent saves it with the intention, so whoever repeats the call has the same key."""

    def decide(steps):
        step = model(steps)
        if step.get("tool") == "order_part":
            step = {**step, "arguments": {**step["arguments"], "key": f"{run_id}/{len(steps)}"}}
        return step

    return decide


def order_tool(supplier):
    return Tool(lambda part, key: supplier.order(key, part), safe_to_repeat=True)


class OutOfStock(Exception):
    pass


def reserve_part(client, db, booking_id, part):
    """Two documents, one decision. Nothing in here may call a model or another company: MongoDB can run it again."""

    def both(session):
        # The booking comes first: if it was made before, we must not ask the stock again.
        db.bookings.insert_one({"_id": booking_id, "part": part}, session=session)
        taken = db.stock.update_one({"_id": part, "count": {"$gt": 0}}, {"$inc": {"count": -1}}, session=session)
        if taken.matched_count == 0:
            raise OutOfStock(part)  # this also takes the booking back

    with client.start_session() as session:
        try:
            session.with_transaction(both)
        except DuplicateKeyError:
            pass  # this booking was made before, and the stock was not touched again
