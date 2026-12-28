"""The agent from the demo. It works until the process stops."""


def answer(question, model, tools):
    steps = [{"kind": "request", "text": question}]  # this list is the whole memory
    while steps[-1]["kind"] != "answer":
        last = steps[-1]
        if last["kind"] == "call":
            steps.append({"kind": "result", "value": tools[last["tool"]].do(**last["arguments"])})
        else:
            steps.append(model(steps))
    return steps[-1]["text"]
