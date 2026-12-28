# Chapter 4 programs: finding the right memory

The mechanic writes: "Chain was replaced." Ten seconds later Mira calls and asks what is happening with her bicycle. The agent searches its memories and answers that the chain is worn and must be replaced. The new note is saved. The search just does not know it yet.

## Two indexes and one question

`code/chapter_04/search.py`:

```python
"""Finding a memory by its words and by its meaning, and also when it is only a second old."""
from datetime import datetime, timedelta, timezone

from pymongo.operations import SearchIndexModel


def indexes(dimensions):
    return [
        SearchIndexModel(name="meaning", type="vectorSearch", definition={"fields": [
            {"type": "vector", "path": "vector", "numDimensions": dimensions, "similarity": "cosine", "quantization": "scalar"},
            {"type": "filter", "path": "shop_id"},
        ]}),
        SearchIndexModel(name="words", type="search", definition={"mappings": {"dynamic": False, "fields": {
            "text": {"type": "string"},
            "shop_id": {"type": "token"},
        }}}),
    ]


def hybrid_search(shop_id, question, vector, limit=5, candidates=200):
    """One ranking by meaning, one by words, joined by $rankFusion. Both are limited to one shop before they rank."""
    return [
        {"$rankFusion": {"input": {"pipelines": {
            "meaning": [{"$vectorSearch": {
                "index": "meaning", "path": "vector", "queryVector": vector,
                "numCandidates": candidates, "limit": limit, "filter": {"shop_id": shop_id},
            }}],
            "words": [
                {"$search": {"index": "words", "compound": {
                    "must": [{"text": {"path": "text", "query": question}}],
                    "filter": [{"equals": {"path": "shop_id", "value": shop_id}}],
                }}},
                {"$limit": limit},
            ],
        }}}},
        {"$limit": limit},
        {"$project": {"vector": 0}},
    ]


def find_memories(collection, shop_id, question, embed, gap=timedelta(seconds=30), limit=5, now=None):
    """The index follows the collection with a delay. So everything younger than `gap` is read directly and put first."""
    now = now or datetime.now(timezone.utc)
    fresh = list(collection.find(
        {"shop_id": shop_id, "created_at": {"$gte": now - gap}}, {"vector": 0},
    ).sort("created_at", -1).limit(limit))
    found = list(collection.aggregate(hybrid_search(shop_id, question, embed(question), limit)))
    known = {memory["_id"] for memory in fresh}
    return fresh + [memory for memory in found if memory["_id"] not in known]
```

`indexes` describes two indexes on the same collection. One finds a memory by its meaning, the other by its words. The field for the shop is part of both, because both searches must be limited to one shop **before** they rank anything.

`hybrid_search` asks both and lets the database join the two rankings. "Joined" means: a memory that stands high in either list stands high in the result, and a memory in both lists comes once.

`find_memories` closes the gap. The search index follows the collection with a delay. So the program reads everything that is younger than 30 seconds directly from the collection, puts it first, and adds what the search found. If the search already knows a new memory, it still comes only once.

## Why both kinds of search?

Search by meaning finds "the drive is worn out" when somebody asks about the chain. Search by words finds the order number, the name of a part or a street, where meaning does not help. A service desk gets both kinds of question in one sentence.

## The free stand-in for an embedding model

The tests use a function that counts words and turns the counts into a list of numbers. It costs nothing and gives the same result every time. It knows nothing about meaning, so it can show that the search runs and stays in its shop. It cannot show that the search is good. For that you need a real model and your own questions, see chapter 9.

## What we tested

- A new memory is found although the search index does not know it, and it comes first.
- A memory that is found both ways comes once.
- Both rankings contain the limit to one shop.
- On a real MongoDB 8.3: the worn chain is found first, the chain of the other shop is never found, and a new memory is there at once through `find_memories`, before the search index has it.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.

**Our own finding about versions.** MongoDB's documentation gives 8.0 as the first version for `$rankFusion`. In MongoDB's image for local work we saw something else:

| Version | `$rankFusion` |
|---|---|
| 8.0.0 | the stage is unknown |
| 8.0.24 and 8.0.40 | refused: "not allowed with the current configuration" |
| 8.2.0, 8.2.11, 8.3.2 and 8.3.18 | works |

We did not test Atlas, where it may be switched on for 8.0. So try one small query on your own system before you plan with it. Without `$rankFusion` you can join the two rankings in your own program: for each list a memory gets 1 divided by (60 plus its place), and the sums give the new order.

**How long was the gap?** On 8.3.18 the search knew a new memory after 0.81 seconds. That is one measurement with one new document on a quiet computer. It says nothing about Atlas under load.
