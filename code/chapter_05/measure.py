"""Measures the texts you really have, so that the cost estimate does not start with a guess."""


def measure(collection, field, sample_size=1000):
    has_text = {field: {"$type": "string"}}
    sample = next(collection.aggregate([
        {"$sample": {"size": sample_size}},
        {"$match": has_text},
        {"$group": {
            "_id": None,
            "average": {"$avg": {"$strLenCP": f"${field}"}},
            "longest": {"$max": {"$strLenCP": f"${field}"}},
        }},
    ]), None)
    if sample is None:
        raise ValueError(f'no text found in the field "{field}"')
    return {
        "documents": collection.count_documents(has_text),
        "average_characters": sample["average"],
        "longest_characters_in_sample": sample["longest"],
    }


def estimator_input(measured, characters_per_token, queries_per_month, tokens_per_query):
    """4 characters per token fits English. For other languages, calculate twice, with 4 and with 2."""
    return {
        "documents": measured["documents"],
        "tokens_per_document": round(measured["average_characters"] / characters_per_token),
        "queries_per_month": queries_per_month,
        "tokens_per_query": tokens_per_query,
    }
