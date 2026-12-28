"""Werkbank, an invented chain of bicycle repair shops: two tools, and a stand-in for the language model."""
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Tool:
    do: Callable
    safe_to_repeat: bool  # looking something up: yes. Ordering, paying, sending: no.


def shop_tools(supplier_orders):
    """supplier_orders stands for the supplier's system. It keeps an order even if our agent dies."""

    def find_repair(customer):
        return {"customer": customer, "bicycle": "city bike", "missing_part": "chain"}

    def order_part(part):
        supplier_orders.insert_one({"part": part})
        return f"{part} ordered"

    return {"find_repair": Tool(find_repair, safe_to_repeat=True), "order_part": Tool(order_part, safe_to_repeat=False)}


def scripted_model(steps):
    """Decides like a language model would, but costs nothing and always decides the same."""
    results = [step["value"] for step in steps if step["kind"] == "result"]
    if not results:
        return {"kind": "call", "tool": "find_repair", "arguments": {"customer": "Mira"}}
    if len(results) == 1:
        return {"kind": "call", "tool": "order_part", "arguments": {"part": results[0]["missing_part"]}}
    return {"kind": "answer", "text": "The chain for your city bike is ordered."}
