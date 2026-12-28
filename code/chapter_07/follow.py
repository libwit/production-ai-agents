"""Listens to a collection and remembers how far it got."""


def follow(collection, bookmarks, name, handle, stop_after=None):
    """`handle` must be safe to repeat: after a crash between the two lines below, the same change comes again."""
    bookmark = bookmarks.find_one({"_id": name})
    only_new_documents = [{"$match": {"operationType": "insert"}}]
    with collection.watch(only_new_documents, resume_after=bookmark["token"] if bookmark else None) as changes:
        for seen, change in enumerate(changes, start=1):
            handle(change["fullDocument"])
            bookmarks.update_one({"_id": name}, {"$set": {"token": change["_id"]}}, upsert=True)
            if seen == stop_after:
                return
