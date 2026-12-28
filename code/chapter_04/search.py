"""Finding a memory by its words and by its meaning, and also when it is only a second old."""
from datetime import datetime, timedelta, timezone

from pymongo.operations import SearchIndexModel

from chapter_03.memories import living


def indexes(dimensions):
    return [
        SearchIndexModel(name="meaning", type="vectorSearch", definition={"fields": [
            {"type": "vector", "path": "vector", "numDimensions": dimensions, "similarity": "cosine", "quantization": "scalar"},
            {"type": "filter", "path": "shop_id"},
            {"type": "filter", "path": "customer_id"},
        ]}),
        SearchIndexModel(name="words", type="search", definition={"mappings": {"dynamic": False, "fields": {
            "text": {"type": "string"},
            "shop_id": {"type": "token"},
            "customer_id": {"type": "token"},
        }}}),
    ]


def hybrid_search(scope, question, vector, now, limit=5, candidates=200):
    """One ranking by meaning, one by words, joined by $rankFusion. Both are limited to the scope before they rank.

    `scope` says whose memories count, for example {"shop_id": "north", "customer_id": "mira"}.
    """
    return [
        {"$rankFusion": {"input": {"pipelines": {
            "meaning": [{"$vectorSearch": {
                "index": "meaning", "path": "vector", "queryVector": vector,
                "numCandidates": candidates, "limit": limit, "filter": scope,
            }}],
            "words": [
                {"$search": {"index": "words", "compound": {
                    "must": [{"text": {"path": "text", "query": question}}],
                    "filter": [{"equals": {"path": field, "value": value}} for field, value in scope.items()],
                }}},
                {"$limit": limit},
            ],
        }}}},
        {"$match": living(now)},
        {"$limit": limit},
        {"$project": {"vector": 0}},
    ]


def find_memories(collection, scope, question, embed, gap=timedelta(seconds=30), limit=5, now=None):
    """The index follows the collection with a delay. So the newest memories inside `gap` are read directly and put first."""
    now = now or datetime.now(timezone.utc)
    fresh = list(collection.find(
        {**scope, "created_at": {"$gte": now - gap}, **living(now)}, {"vector": 0},
    ).sort("created_at", -1).limit(limit))
    found = list(collection.aggregate(hybrid_search(scope, question, embed(question), now, limit)))
    known = {memory["_id"] for memory in fresh}
    return fresh + [memory for memory in found if memory["_id"] not in known]
