"""The only way from a tool to the data. What it may see comes from the login and never from the model."""

PLAIN = {"$and", "$or", "$nor", "$not", "$eq", "$ne", "$gt", "$gte", "$lt", "$lte", "$in", "$nin", "$exists", "$regex"}


def check(query):
    """Comparing is allowed, calculating is not ($expr, $where and others). An error in a calculation can show the text of a document."""
    if isinstance(query, dict):
        for name, value in query.items():
            if name.startswith("$") and name not in PLAIN:
                raise PermissionError(name)
            check(value)
    elif isinstance(query, (list, tuple)):
        for part in query:
            check(part)


class Door:
    """`scope` is what every document must match, for example {"shop_id": "north", "customer_id": "mira"}."""

    def __init__(self, db, scope, collections):
        if not scope or None in scope.values():
            raise ValueError("a door without a scope would be open to everybody")
        self._db = db
        self._scope = dict(scope)
        self._collections = frozenset(collections)

    def _open(self, collection):
        if collection not in self._collections:
            raise PermissionError(collection)
        return self._db[collection]

    def find(self, collection, query, limit=20):
        check(query)
        # Both conditions must hold. Whatever the query says, it can only make the result smaller.
        return list(self._open(collection).find({"$and": [self._scope, query]}).limit(limit))

    def add(self, collection, document):
        return self._open(collection).insert_one({**document, **self._scope}).inserted_id

    def search_by_meaning(self, collection, index, vector, limit=5, candidates=200):
        # The index must list each field of the scope as a filter, see chapter 4.
        return list(self._open(collection).aggregate([
            {"$vectorSearch": {
                "index": index, "path": "vector", "queryVector": vector,
                "numCandidates": candidates, "limit": limit, "filter": self._scope,
            }},
            {"$project": {"vector": 0}},
        ]))

    # There is no aggregate() here on purpose. A free pipeline can read other collections with $lookup or $unionWith.
