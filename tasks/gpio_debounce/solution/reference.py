def process(request):
    level = stable = request["initial"]
    pending = None
    transitions = []
    for tick, edge in [*request["edges"], (request["end"], None)]:
        if pending is not None and pending <= tick:
            stable = level
            transitions.append([pending, stable])
            pending = None
        if edge is not None and edge != level:
            level = edge
            pending = tick + request["hold"] if level != stable else None
    return {"transitions": transitions}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
