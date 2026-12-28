"""The same agent, but every step is in the database before the next one begins."""


class NeedsPerson(Exception):
    """The run stopped during an action that must not happen twice. Nobody can tell from here whether it happened."""


def work(runs, run_id, model, tools):
    """Finishes a run. After a crash, call it again: it goes on where the record ends."""
    steps = runs.steps(run_id)

    open_call = steps[-1] if steps[-1]["kind"] == "call" else None
    if open_call and not tools[open_call["tool"]].safe_to_repeat:
        raise NeedsPerson(f"{run_id}: did {open_call['tool']} {open_call['arguments']} happen?")

    while steps[-1]["kind"] != "answer":
        last = steps[-1]
        if last["kind"] == "call":
            step = {"kind": "result", "value": tools[last["tool"]].do(**last["arguments"])}
        else:
            step = model(steps)
        runs.append(run_id, len(steps), step)
        steps.append(step)
    return steps[-1]["text"]
