"""One database for every test: a real MongoDB if MONGODB_URI is set, otherwise a stand-in in memory.

The stand-in checks our logic. It proves nothing about MongoDB itself.
"""
import os
import re
import time
from hashlib import sha256
from uuid import uuid4

import mongomock
import pytest
from pymongo import MongoClient

URI = os.environ.get("MONGODB_URI")

needs_mongodb = pytest.mark.skipif(not URI, reason="not executed locally: deferred, needs a real MongoDB (MONGODB_URI)")


def pytest_report_header():
    return "database: MongoDB from MONGODB_URI" if URI else "database: stand-in in memory, says nothing about MongoDB itself"


@pytest.fixture
def db():
    client = MongoClient(URI) if URI else mongomock.MongoClient()
    name = f"werkbank_test_{uuid4().hex}"  # a new name each time, so only our own data is dropped below
    yield client[name]
    client.drop_database(name)


def wait_until(condition, seconds=120):
    """Returns how many seconds it took."""
    started = time.monotonic()
    while not condition():
        assert time.monotonic() - started < seconds, f"still not true after {seconds} seconds"
        time.sleep(0.05)
    return time.monotonic() - started


def wait_for_indexes(collection):
    return wait_until(lambda: all(index["queryable"] for index in collection.list_search_indexes()))


def toy_vector(text, size=64):
    """A free stand-in for an embedding model: it counts words. It knows nothing about meaning."""
    vector = [0.001] * size
    for word in re.findall(r"\w+", text.lower()):
        vector[int(sha256(word.encode()).hexdigest(), 16) % size] += 1.0
    return vector
