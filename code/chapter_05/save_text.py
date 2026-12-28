"""For programs that call an embedding service themselves: never pay twice for the same words."""
from hashlib import sha256


def save_text(collection, document_id, text, model, embed):
    """Returns True if a vector was paid for. `embed(text, model)` calls the service."""
    fingerprint = sha256(f"{model}\n{text}".encode()).hexdigest()  # another model needs another vector
    if collection.find_one({"_id": document_id, "fingerprint": fingerprint}, {"_id": 1}):
        return False
    vector = embed(text, model)
    # One update for all three, so a text can never stand beside the vector of an older text.
    collection.update_one({"_id": document_id}, {"$set": {"text": text, "fingerprint": fingerprint, "vector": vector}}, upsert=True)
    return True
