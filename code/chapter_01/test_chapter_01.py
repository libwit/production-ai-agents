import os
import subprocess
import sys

import pytest

from chapter_01 import forgetful
from chapter_01.agent import NeedsPerson, work
from chapter_01.runs import Runs, StepAlreadyWritten
from chapter_01.shop import Tool, scripted_model, shop_tools
from conftest import needs_mongodb

QUESTION = "My bike stands still. Can you fix it?"
ANSWER = "The chain for your city bike is ordered."


class Crash(BaseException):
    """The process is gone. Not an Exception, so no code can catch it by accident."""


class Fuse:
    """Counts the moments in which a process can die, and dies in the chosen one."""

    def __init__(self, dies_at=None):
        self.moment = 0
        self.dies_at = dies_at

    def around(self, function):
        def guarded(*args, **kwargs):
            self.burn()  # dies before the work is done
            result = function(*args, **kwargs)
            self.burn()  # the work is done, but nobody hears about it
            return result
        return guarded

    def burn(self):
        self.moment += 1
        if self.moment == self.dies_at:
            raise Crash


def parts_with_fuse(db, fuse):
    tools = {name: Tool(fuse.around(tool.do), tool.safe_to_repeat) for name, tool in shop_tools(db.supplier_orders).items()}
    runs = Runs(db.runs)
    runs.append = fuse.around(runs.append)
    return runs, fuse.around(scripted_model), tools


def fresh_parts(db):
    return parts_with_fuse(db, Fuse())


MOMENTS = 20  # 3 decisions, 2 tools and 5 writes, each with a moment before and after


def test_there_are_as_many_moments_as_we_try(db):
    fuse = Fuse()
    runs, model, tools = parts_with_fuse(db, fuse)
    runs.start("r1", QUESTION)
    assert work(runs, "r1", model, tools) == ANSWER
    assert fuse.moment == MOMENTS


@pytest.mark.parametrize("moment", range(1, MOMENTS + 1))
def test_whenever_it_dies_no_part_is_ordered_twice(db, moment):
    runs, model, tools = parts_with_fuse(db, Fuse(dies_at=moment))
    runs.start("r1", QUESTION)
    with pytest.raises(Crash):
        work(runs, "r1", model, tools)

    runs, model, tools = fresh_parts(db)  # a new process that knows only the database
    ordered_before = db.supplier_orders.count_documents({})
    if db.runs.find_one({"_id": "r1"})["steps"][-1].get("tool") == "order_part":
        with pytest.raises(NeedsPerson):
            work(runs, "r1", model, tools)
        assert db.supplier_orders.count_documents({}) == ordered_before
    else:
        assert work(runs, "r1", model, tools) == ANSWER
        assert db.supplier_orders.count_documents({}) == 1


def test_only_an_open_order_needs_a_person(db):
    """Of the 20 moments, 4 leave the order open: after its intention is written, until its result is written."""
    needs_person = []
    for moment in range(1, MOMENTS + 1):
        run_id = f"r{moment}"
        runs, model, tools = parts_with_fuse(db, Fuse(dies_at=moment))
        runs.start(run_id, QUESTION)
        with pytest.raises(Crash):
            work(runs, run_id, model, tools)
        runs, model, tools = fresh_parts(db)
        try:
            work(runs, run_id, model, tools)
        except NeedsPerson:
            needs_person.append(moment)
    assert needs_person == [12, 13, 14, 15]


def test_the_demo_agent_orders_twice(db):
    _, model, tools = parts_with_fuse(db, Fuse(dies_at=8))  # directly after the order went out
    with pytest.raises(Crash):
        forgetful.answer(QUESTION, model, tools)
    _, model, tools = fresh_parts(db)
    forgetful.answer(QUESTION, model, tools)
    assert db.supplier_orders.count_documents({}) == 2


def test_two_processes_cannot_write_the_same_step(db):
    runs = Runs(db.runs)
    runs.start("r1", QUESTION)
    runs.append("r1", 1, {"kind": "answer", "text": "first"})
    with pytest.raises(StepAlreadyWritten):
        runs.append("r1", 1, {"kind": "answer", "text": "second"})
    assert [step.get("text") for step in runs.steps("r1")] == [QUESTION, "first"]


def test_starting_twice_keeps_the_first_run(db):
    runs = Runs(db.runs)
    runs.start("r1", QUESTION)
    runs.append("r1", 1, {"kind": "answer", "text": "done"})
    runs.start("r1", "another question")
    assert len(runs.steps("r1")) == 2


def test_unfinished_runs_can_be_found_after_a_restart(db):
    runs = Runs(db.runs)
    runs.start("r1", QUESTION)
    runs.start("r2", QUESTION)
    runs.append("r2", 1, {"kind": "answer", "text": "done"})
    assert runs.unfinished() == ["r1"]


@needs_mongodb
def test_a_killed_process_is_continued_by_a_new_one(db):
    def start(*more):
        command = [sys.executable, "-m", "chapter_01.demo", "r1", "--database", db.name, *more]
        return subprocess.run(command, capture_output=True, text=True, env=os.environ, timeout=60)

    assert start("--die-after", "find_repair").returncode == 1
    assert db.supplier_orders.count_documents({}) == 0
    assert ANSWER in start().stdout
    assert db.supplier_orders.count_documents({}) == 1


@needs_mongodb
def test_a_process_killed_after_the_order_asks_for_a_person(db):
    def start(*more):
        command = [sys.executable, "-m", "chapter_01.demo", "r1", "--database", db.name, *more]
        return subprocess.run(command, capture_output=True, text=True, env=os.environ, timeout=60)

    assert start("--die-after", "order_part").returncode == 1
    assert "A person must look at this" in start().stdout
    assert db.supplier_orders.count_documents({}) == 1
