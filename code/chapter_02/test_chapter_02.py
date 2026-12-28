import pytest
from pymongo.errors import WriteError

from chapter_01.agent import NeedsPerson, work
from chapter_01.runs import StepAlreadyWritten
from chapter_01.shop import scripted_model, shop_tools
from chapter_01.test_chapter_01 import ANSWER, MOMENTS, QUESTION, Crash, Fuse
from chapter_02.growth import steps_until_full
from chapter_02.step_store import StepStore
from conftest import needs_mongodb


@pytest.fixture
def store(db):
    store = StepStore(db)
    store.create_indexes()
    return store


def test_a_run_with_large_results_fills_its_document():
    small = {"kind": "result", "value": "x" * 1_000}
    large = {"kind": "result", "value": "x" * 100_000}  # a web page or a long file
    assert 15_000 < steps_until_full(small) < 17_000
    assert 160 < steps_until_full(large) < 168


@pytest.mark.parametrize("moment", range(1, MOMENTS + 1))
def test_the_agent_of_chapter_1_survives_with_this_store_too(db, store, moment):
    fuse = Fuse(dies_at=moment)
    tools = shop_tools(db.supplier_orders)
    order = tools["order_part"]
    tools["order_part"] = type(order)(fuse.around(order.do), order.safe_to_repeat)
    find = tools["find_repair"]
    tools["find_repair"] = type(find)(fuse.around(find.do), find.safe_to_repeat)
    dying = StepStore(db)
    dying.append = fuse.around(dying.append)

    store.start("r1", QUESTION)
    with pytest.raises(Crash):
        work(dying, "r1", fuse.around(scripted_model), tools)
    try:
        assert work(store, "r1", scripted_model, shop_tools(db.supplier_orders)) == ANSWER
        assert db.supplier_orders.count_documents({}) == 1
        assert store.unfinished() == []
    except NeedsPerson:
        assert db.supplier_orders.count_documents({}) <= 1
        assert store.unfinished() == ["r1"]


def test_two_processes_cannot_write_the_same_step(store):
    store.start("r1", QUESTION)
    store.append("r1", 1, {"kind": "answer", "text": "first"})
    with pytest.raises(StepAlreadyWritten):
        store.append("r1", 1, {"kind": "answer", "text": "second"})
    assert store.steps("r1")[-1]["text"] == "first"


def test_a_crash_between_answer_and_done_is_repaired(db, store):
    store.start("r1", QUESTION)
    db.run_steps.insert_one({"run_id": "r1", "number": 1, "kind": "answer", "text": "done"})  # and then the process died
    assert db.runs.find_one({"_id": "r1"})["done"] is False
    assert store.unfinished() == []
    assert db.runs.find_one({"_id": "r1"})["done"] is True


@needs_mongodb
def test_the_database_refuses_a_step_of_an_unknown_kind(db):
    store = StepStore(db)
    store.prepare()
    store.start("r1", QUESTION)
    with pytest.raises(WriteError, match="failed validation"):
        store.append("r1", 1, {"kind": "guess", "text": "maybe"})
