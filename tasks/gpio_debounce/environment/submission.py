def process(request):
    stable = request["initial"]
    accepted_at = 0
    transitions = []
    for tick, level in request["edges"]:
        if level != stable and tick - accepted_at >= request["hold"]:
            transitions.append([tick, level])
            stable = level
            accepted_at = tick
    return {"transitions": transitions}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
