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
