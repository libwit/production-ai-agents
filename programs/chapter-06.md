# Chapter 6 programs: tools without regret

At the end of chapter 1 the agent still needed a person in 4 of 20 cases, because nobody could tell whether the order went out. And the shop has a new problem: two customers were promised the last chain.

## Orders that can be repeated

`code/chapter_06/orders.py`:

```python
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
```

`Supplier` stands for the system of another company. It takes a key with each order. If the same key comes again, it does not order again and gives the same answer. Many payment and order services work this way; ask yours before you rely on it.

`with_order_key` stands between the model and the agent. When the model decides to order, it adds a key made of the run and the place in the record. The agent of chapter 1 saves each decision before it acts, so **the key is saved together with the intention**. Whoever repeats the call later reads the same key. A second wish for the same part, in another run, has another key and is a real second order.

Our first version made the key at the moment of the order, from the length of the record at that moment. That looked the same and was wrong. A slow worker could wake up after somebody else had finished the run. The record was longer by then, the key was a new one, and the chain was ordered twice. A key must be made before the action and saved, never made during it.

With this, `order_part` is safe to repeat. The agent itself does not change. It reads that the tool is safe, repeats the call, and no person is asked.

## Two documents, one decision

`reserve_part` takes one part from the stock and writes the booking. Either both happen or none. The booking is written first. If the same booking comes again, the database refuses it before the stock is touched, also when the stock is empty by now.

Nothing in the function `both` calls a language model or another company. The driver may run this function more than once, and an order that goes out twice cannot be taken back by a database.

## What we tested

- The agent is stopped in each of the 20 moments of chapter 1. The next process always finishes, never asks a person, and there is exactly one order.
- A worker falls asleep with the call in its hand. Another one orders and finishes the run. The first one wakes up and calls the supplier too: there is still one order, and its step is refused.
- The same key gives one order, two keys give two.
- On a real MongoDB: the last part goes to one booking. A repeated booking keeps it. The next booking is refused and leaves nothing behind.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.

Stock and booking were tested on the real MongoDB only, because the stand-in has no transactions.
