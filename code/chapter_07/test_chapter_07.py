import threading
from datetime import datetime, timedelta, timezone

import pytest

from chapter_07.follow import follow
from chapter_07.jobs import Jobs, LeaseLost
from conftest import needs_mongodb, wait_until

NOW = datetime.now(timezone.utc)
A_MINUTE = timedelta(minutes=1)


def test_a_job_has_one_worker(db):
    jobs = Jobs(db.jobs)
    jobs.add("m1", "answer Mira")
    assert jobs.take(now=NOW)["_id"] == "m1"
    assert jobs.take(now=NOW) is None


def test_the_job_of_a_dead_worker_is_free_again(db):
    jobs = Jobs(db.jobs)
    jobs.add("m1", "answer Mira")
    jobs.take(lease=A_MINUTE, now=NOW)
    second = jobs.take(lease=A_MINUTE, now=NOW + A_MINUTE)
    assert (second["_id"], second["attempt"]) == ("m1", 2)


def test_a_worker_that_was_only_slow_cannot_overwrite_the_result(db):
    jobs = Jobs(db.jobs)
    jobs.add("m1", "answer Mira")
    slow = jobs.take(lease=A_MINUTE, now=NOW)
    quick = jobs.take(lease=A_MINUTE, now=NOW + A_MINUTE)
    jobs.finish(quick, "from the second worker")
    with pytest.raises(LeaseLost):
        jobs.finish(slow, "from the first worker")
    assert db.jobs.find_one({"_id": "m1"})["result"] == "from the second worker"


def test_the_same_event_twice_gives_one_job(db):
    jobs = Jobs(db.jobs)
    jobs.add("m1", "answer Mira")
    jobs.finish(jobs.take(), "done")
    jobs.add("m1", "answer Mira")
    assert jobs.take() is None


@needs_mongodb
def test_two_hundred_jobs_and_eight_workers(db):
    jobs = Jobs(db.jobs)
    for number in range(200):
        jobs.add(f"m{number}", "answer")
    taken = []

    def worker():
        while job := jobs.take():
            taken.append(job["_id"])
            jobs.finish(job, "done")

    workers = [threading.Thread(target=worker) for _ in range(8)]
    [one.start() for one in workers]
    [one.join() for one in workers]
    assert len(taken) == len(set(taken)) == 200


@needs_mongodb
def test_the_listener_goes_on_where_it_stopped(db):
    db.create_collection("messages")
    db.create_collection("bookmarks")
    jobs = Jobs(db.jobs)
    asleep = threading.Event()

    def listen(stop_after, handle):
        follow(db.messages, db.bookmarks, "inbox", handle, stop_after)

    def to_job(message):
        jobs.add(message["_id"], message["text"])

    first = threading.Thread(target=listen, args=(1, to_job))
    first.start()
    asleep.wait(2)  # give the listener time to open its stream
    db.messages.insert_one({"_id": "m1", "text": "first"})
    first.join(30)
    db.messages.insert_many([{"_id": "m2", "text": "while nobody listens"}, {"_id": "m3", "text": "nobody still"}])

    class Crash(Exception):
        pass

    def dies_after_the_work(message):
        to_job(message)
        raise Crash

    with pytest.raises(Crash):
        listen(1, dies_after_the_work)  # m2 has a job, but the bookmark was not moved
    listen(2, to_job)  # m2 comes again, then m3
    wait_until(lambda: db.jobs.count_documents({}) == 3, seconds=5)
    assert sorted(job["_id"] for job in db.jobs.find()) == ["m1", "m2", "m3"]
