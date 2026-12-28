# Chapter 5 programs: what embeddings really cost

Werkbank wants to make a million old repair notes searchable. Someone asks what that costs per month. In the meeting there are three answers: "almost nothing", "about a thousand" and "it depends". All three are guesses. This chapter turns the question into a few numbers and a small program.

This chapter stands alone. An embedding is a list of numbers that stands for the meaning of a text. A service turns text into that list and charges by the token, a piece of a word. The database keeps the lists in an index and compares them when somebody searches.

## Measure your own texts first

`code/chapter_05/measure.py`:

```python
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
```

The first unknown is the length of your texts. `measure` takes a random sample from the collection and lets the database count characters. It ignores documents without a text, and it stops with an error if the field name is wrong, because an average of nothing would look like a very cheap month.

`estimator_input` turns characters into tokens. Four characters for a token is a rule of thumb for English. For other languages calculate twice, with 4 and with 2, and work with the range.

## The estimator

The folder `skills/embedding-cost-estimator` holds a small program that does the sums. It runs on your own computer, needs no key and sends nothing. It can be used as a skill by a coding agent, or by hand:

```
node skills/embedding-cost-estimator/scripts/estimate.mjs skills/embedding-cost-estimator/examples/three-repair-shops.json
```

The example has 1,000,000 notes with 500 tokens each, 20,000 new notes and 100,000 rewritten ones a month, and 300,000 searches a month with 30 tokens each. Its output, with list prices as of 28 December 2026, without tax and without the cost of the cluster:

| Way | Model | First build | First month | Each month after that |
|---|---|---|---|---|
| Automated Embedding in Atlas | voyage-4-lite | $6.00 | $7.38 | $1.38 |
| Automated Embedding in Atlas | voyage-4 | $18.00 | $22.14 | $4.14 |
| Automated Embedding in Atlas | voyage-4-large | $36.00 | $44.28 | $8.28 |
| Voyage API called directly | voyage-4 | $18.00 | $22.14 | $4.14 |

The first build needs 500 million tokens. 200 million of them are free, once for each model. The changes need 60 million tokens a month and the searches 9 million. So **searching is the smallest part of this bill**, and the rewritten notes are the largest part of the later months.

The program also shows the way with a batch job, if you call the Voyage API yourself: use up the free tokens in normal calls and send the rest as a batch, and the build with voyage-4 costs $12.06. Sending everything as one batch costs $20.10, more than normal calls, because a batch gets no free tokens.

And it shows the memory for the vectors, with 1,024 numbers each:

| Stored as | Today | In 12 months | Plan for |
|---|---|---|---|
| `float`, full precision | 3.81 GiB | 4.73 GiB | 5.20 GiB |
| `scalar` | 1.02 GiB | 1.26 GiB | 1.39 GiB |
| `binary` | 0.16 GiB | 0.20 GiB | 0.22 GiB |

"Plan for" is the size in 12 months plus 10 percent. The sizes are without the other data of the index.

## Two ways to get a vector index

`code/chapter_05/indexes.py`:

```python
"""Two ways to get a vector index. They start with different settings, so both name the setting that decides the memory."""
from pymongo.operations import SearchIndexModel


def atlas_makes_the_vectors(name, text_field, model="voyage-4", quantization="scalar"):
    """Left out, `quantization` is scalar."""
    return SearchIndexModel(name=name, type="vectorSearch", definition={"fields": [{
        "type": "autoEmbed",
        "modality": "text",
        "path": text_field,
        "model": model,
        "quantization": quantization,  # float, scalar, binary or binaryNoRescore
    }]})


def you_bring_the_vectors(name, vector_field, dimensions, similarity="cosine", quantization="none"):
    """Left out, `quantization` is none: every vector is held in memory in full precision."""
    return SearchIndexModel(name=name, type="vectorSearch", definition={"fields": [{
        "type": "vector",
        "path": vector_field,
        "numDimensions": dimensions,
        "similarity": similarity,
        "quantization": quantization,  # none, scalar or binary
    }]})
```

Either the database makes the vectors from a text field, or your program brings them. The two ways start with different settings for how vectors are stored. That is why both functions name the setting, although it could be left out.

## Never pay twice for the same words

`code/chapter_05/save_text.py`:

```python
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
```

This is for programs that call an embedding service themselves. A fingerprint of the model and the text stands beside the vector. If both are the same as before, nothing is sent and nothing is paid. The model is part of the fingerprint, because vectors of different models usually cannot be compared. The voyage-4 models are an exception: Voyage says that their vectors are compatible with each other.

Text, fingerprint and vector are written in one update of one document. So a text can never stand beside the vector of an older text.

With Automated Embedding you do not need this. It makes a new vector only when the text field changes.

## What do smaller vectors cost in quality?

`code/chapter_05/recall.py`:

```python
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
```

Smaller vectors save memory, and the search gets less exact. How much less depends on your texts, so nobody can tell you from outside. `average_recall` measures it: it asks each question twice, once with the fast search and once with the exact one, which compares every vector. The share of right documents that the fast search also found is the recall.

## What we tested

- The path from the measurement to the estimator gives the sums we worked out by hand.
- The same words are paid once. New words or another model are paid again, and the document then holds the new text with the new vector.
- The estimator has 12 tests of its own. Their expected numbers were worked out by hand first.
- On a real MongoDB: only real texts are measured, a wrong field name stops the program, and three indexes with `none`, `scalar` and `binary` can be searched and measured.

**Where it ran:** on 28 December 2026 with the stand-in in memory, and on MongoDB 8.0.40 and 8.3.18 in MongoDB's image for local work (`mongodb/mongodb-atlas-local`), on a free GitHub computer with Python 3.12 and PyMongo 4.20.3.

The three kinds of storage were tested with 2,000 random vectors of 256 numbers, 20 questions, the 10 best hits and 200 candidates. The recall was 1.0 without quantization, 0.925 with `scalar` and 0.625 with `binary`. Random vectors are a hard and unnatural case. The numbers show that the measurement works, not what your texts will give.
