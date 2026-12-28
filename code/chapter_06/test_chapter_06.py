from dataclasses import replace

import pytest

from chapter_01.agent import work
from chapter_01.runs import Runs
from chapter_01.shop import scripted_model, shop_tools
from chapter_01.test_chapter_01 import ANSWER, MOMENTS, QUESTION, Crash, Fuse
from chapter_06.orders import OutOfStock, Supplier, reserve_part, with_order_key
from conftest import needs_mongodb


def parts(db, fuse):
    runs = Runs(db.runs)
    tools = with_order_key(shop_tools(db.unused), Supplier(db.supplier_orders), runs, "r1")
    runs.append = fuse.around(runs.append)
    return runs, fuse.around(scripted_model), {name: replace(tool, do=fuse.around(tool.do)) for name, tool in tools.items()}


@pytest.mark.parametrize("moment", range(1, MOMENTS + 1))
def test_whenever_it_dies_the_next_one_finishes_without_a_person(db, moment):
    runs, model, tools = parts(db, Fuse(dies_at=moment))
    runs.start("r1", QUESTION)
    with pytest.raises(Crash):
        work(runs, "r1", model, tools)
    runs, model, tools = parts(db, Fuse())
    assert work(runs, "r1", model, tools) == ANSWER
    assert db.supplier_orders.count_documents({}) == 1


def test_a_second_wish_for_the_same_part_is_a_second_order(db):
    supplier = Supplier(db.supplier_orders)
    supplier.order("r1/4", "chain")
    supplier.order("r1/4", "chain")
    supplier.order("r2/4", "chain")
    assert db.supplier_orders.count_documents({}) == 2


@needs_mongodb
def test_stock_and_booking_change_together_or_not_at_all(db):
    db.stock.insert_one({"_id": "chain", "count": 1})
    db.create_collection("bookings")
    reserve_part(db.client, db, "b1", "chain")
    reserve_part(db.client, db, "b1", "chain")  # the last part is gone, but this booking has it
    assert db.stock.find_one({"_id": "chain"})["count"] == 0
    with pytest.raises(OutOfStock):
        reserve_part(db.client, db, "b2", "chain")
    assert [booking["_id"] for booking in db.bookings.find()] == ["b1"]


@needs_mongodb
def test_the_same_booking_twice_takes_one_part(db):
    db.stock.insert_one({"_id": "chain", "count": 5})
    db.create_collection("bookings")
    reserve_part(db.client, db, "b1", "chain")
    reserve_part(db.client, db, "b1", "chain")
    assert db.stock.find_one({"_id": "chain"})["count"] == 4
