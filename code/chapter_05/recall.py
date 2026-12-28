"""Smaller vectors save memory. This measures what they cost in quality, on your own questions."""


def recall(found, truth):
    """Share of the right documents that were found."""
    return len(set(found) & set(truth)) / len(truth)


def search(collection, index, field, vector, limit, candidates=None):
    """With `candidates` the fast search, without it the exact one, which compares every vector."""
    how = {"exact": True} if candidates is None else {"numCandidates": candidates}
    hits = collection.aggregate([
        {"$vectorSearch": {"index": index, "path": field, "queryVector": vector, "limit": limit, **how}},
        {"$project": {"_id": 1}},
    ])
    return [hit["_id"] for hit in hits]


def average_recall(collection, index, field, question_vectors, limit=10, candidates=200):
    shares = [
        recall(search(collection, index, field, vector, limit, candidates), search(collection, index, field, vector, limit))
        for vector in question_vectors
    ]
    return sum(shares) / len(shares)
