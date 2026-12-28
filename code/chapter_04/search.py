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
