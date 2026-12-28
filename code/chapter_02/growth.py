"""How long can a run get before its single document is full?"""
from bson import encode

LIMIT = 16 * 1024 * 1024  # bytes in one document


def steps_until_full(step):
    sample = 1000
    bytes_per_step = len(encode({"steps": [step] * sample})) / sample
    return int(LIMIT / bytes_per_step)
