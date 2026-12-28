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
