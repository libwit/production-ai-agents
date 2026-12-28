"""The only way from a tool to the data. The shop comes from the login and never from the model."""


class ShopDoor:
    def __init__(self, db, shop_id):
        self._db = db
        self._shop_id = shop_id

    def find(self, collection, query, limit=20):
        # Both conditions must hold. Whatever the query says about shops, it can only make the result smaller.
        return list(self._db[collection].find({"$and": [{"shop_id": self._shop_id}, query]}).limit(limit))

    def add(self, collection, document):
        return self._db[collection].insert_one({**document, "shop_id": self._shop_id}).inserted_id

    def search_by_meaning(self, collection, index, vector, limit=5, candidates=200):
        return list(self._db[collection].aggregate([
            {"$vectorSearch": {
                "index": index, "path": "vector", "queryVector": vector,
                "numCandidates": candidates, "limit": limit, "filter": {"shop_id": self._shop_id},
            }},
            {"$project": {"vector": 0}},
        ]))

    # There is no aggregate() here on purpose. A free pipeline can read other collections with $lookup or $unionWith.
