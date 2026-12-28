"""Actions that can be repeated without doing harm."""
from dataclasses import replace
from datetime import datetime, timezone

from pymongo.errors import DuplicateKeyError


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


def with_order_key(tools, supplier, runs, run_id):
    """The key is the place of the call in the record of the run. A repeated call has the same place, so the same key."""

    def order_part(part):
        return supplier.order(f"{run_id}/{len(runs.steps(run_id))}", part)

    return {**tools, "order_part": replace(tools["order_part"], do=order_part, safe_to_repeat=True)}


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
