# Chapter 1 programs: the agent that forgot

Werkbank's agent answers a customer whose bicycle does not move. It looks up the repair, orders the missing chain and says so. In the demo this works every time. Then the process is restarted in the middle of a run, and the customer gets two chains or none.

## The agent from the demo

`code/chapter_01/forgetful.py`:

```python
"""The agent from the demo. It works until the process stops."""


def answer(question, model, tools):
    steps = [{"kind": "request", "text": question}]  # this list is the whole memory
    while steps[-1]["kind"] != "answer":
        last = steps[-1]
        if last["kind"] == "call":
            steps.append({"kind": "result", "value": tools[last["tool"]].do(**last["arguments"])})
        else:
            steps.append(model(steps))
    return steps[-1]["text"]
```

The list `steps` is everything the agent knows. It lives in the memory of one process. If the process ends after the order went out and before the answer was given, the next process starts with an empty list. It looks up the repair again and orders again.

## The tools, and a stand-in for the language model

`code/chapter_01/shop.py`:

```python
"""Werkbank, an invented chain of bicycle repair shops: two tools, and a stand-in for the language model."""
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Tool:
    do: Callable
    safe_to_repeat: bool  # looking something up: yes. Ordering, paying, sending: no.


def shop_tools(supplier_orders):
    """supplier_orders stands for the supplier's system. It keeps an order even if our agent dies."""

    def find_repair(customer):
        return {"customer": customer, "bicycle": "city bike", "missing_part": "chain"}

    def order_part(part):
        supplier_orders.insert_one({"part": part})
        return f"{part} ordered"

    return {"find_repair": Tool(find_repair, safe_to_repeat=True), "order_part": Tool(order_part, safe_to_repeat=False)}


def scripted_model(steps):
    """Decides like a language model would, but costs nothing and always decides the same."""
    results = [step["value"] for step in steps if step["kind"] == "result"]
    if not results:
        return {"kind": "call", "tool": "find_repair", "arguments": {"customer": "Mira"}}
    if len(results) == 1:
        return {"kind": "call", "tool": "order_part", "arguments": {"part": results[0]["missing_part"]}}
    return {"kind": "answer", "text": "The chain for your city bike is ordered."}
```

Each tool says about itself whether it is safe to repeat. Looking up a repair is safe. Ordering a part is not. The stand-in for the language model always decides the same, so the example costs nothing and can be tested.

## The record of a run

`code/chapter_01/runs.py`:

```python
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
```

One document holds one run, with every step inside it. Three details carry the weight:

1. **`start` can be called twice.** It writes the first step only if the run does not exist yet. For this to help, the id must come with the customer's message. An id made up at the start would be new after every restart.
2. **`append` names the number of steps it knows.** The filter asks for a list of exactly that length, and the update makes the list longer. If another process was faster, the filter no longer matches, nothing is written, and the caller gets `StepAlreadyWritten`.
3. **The step and the word "done" change in one update of one document.** There is no moment in which one is written and the other is not.

## The agent that writes everything down

`code/chapter_01/agent.py`:

```python
"""The same agent, but every step is in the database before the next one begins."""


class NeedsPerson(Exception):
    """The run stopped during an action that must not happen twice. Nobody can tell from here whether it happened."""


def work(runs, run_id, model, tools):
    """Finishes a run. After a crash, call it again: it goes on where the record ends."""
    steps = runs.steps(run_id)

    open_call = steps[-1] if steps[-1]["kind"] == "call" else None
    if open_call and not tools[open_call["tool"]].safe_to_repeat:
        raise NeedsPerson(f"{run_id}: did {open_call['tool']} {open_call['arguments']} happen?")

    while steps[-1]["kind"] != "answer":
        last = steps[-1]
        if last["kind"] == "call":
            step = {"kind": "result", "value": tools[last["tool"]].do(**last["arguments"])}
        else:
            step = model(steps)
        runs.append(run_id, len(steps), step)
        steps.append(step)
    return steps[-1]["text"]
```

The order of the lines is the point. The model decides, the decision is saved, and only then the tool is called. The result is saved before the model is asked again. So the record always shows the intention before the action.

After a crash the last step in the record tells the new process what to do. If the last step is a result, ask the model. If it is a call of a tool that is safe to repeat, repeat it. If it is a call of a tool that is not safe to repeat, stop and ask a person, because nobody can tell from the record whether the order went out.

## Kill it yourself

`code/chapter_01/demo.py`:

```python
"""Try it yourself, with a real MongoDB:

    export MONGODB_URI="mongodb://localhost:27017/?directConnection=true"
    python -m chapter_01.demo message-1 --die-after find_repair    # the process dies in the middle of the run
    python -m chapter_01.demo message-1                            # a new process finishes the run

With --die-after order_part the second start asks for a person, because the order may have gone out.
"""
import argparse
import os

from pymongo import MongoClient

from chapter_01.agent import NeedsPerson, work
from chapter_01.runs import Runs
from chapter_01.shop import Tool, scripted_model, shop_tools


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("run_id")
    parser.add_argument("--die-after", metavar="TOOL")
    parser.add_argument("--database", default="werkbank")
    options = parser.parse_args()

    db = MongoClient(os.environ["MONGODB_URI"])[options.database]
    tools = shop_tools(db.supplier_orders)
    if options.die_after:
        doomed = tools[options.die_after]

        def do_and_die(**arguments):
            doomed.do(**arguments)
            os._exit(1)  # no clean-up and no goodbye, like a lost machine

        tools[options.die_after] = Tool(do_and_die, doomed.safe_to_repeat)

    runs = Runs(db.runs)
    runs.start(options.run_id, "My bike stands still. Can you fix it?")
    try:
        print(work(runs, options.run_id, scripted_model, tools))
    except NeedsPerson as question:
        print(f"A person must look at this: {question}")


if __name__ == "__main__":
    main()
```

`os._exit(1)` ends the process at once, without any clean-up, as a lost machine would.

## What we tested

The run has 20 moments in which the process can die: before and after each of 3 decisions, 2 tool calls and 5 writes. The test stops the agent in each of the 20 moments and lets a new process go on with nothing but the database.

- In 16 of 20 cases the new process finishes the run with exactly one order.
- In 4 of 20 cases the order is open: its intention is written and its result is not. The agent then asks a person. In these cases the supplier has no order or one order, never two.
- The agent from the demo, stopped after its order, orders a second chain.
- If two processes want to write the same step, one of them succeeds and the other gets `StepAlreadyWritten`.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.

On the real MongoDB a real process was killed twice. Killed after looking up the repair, the run was finished by a new process. Killed after the order, the new process asked for a person.
