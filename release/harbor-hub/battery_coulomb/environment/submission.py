def process(request):
    charge = request["initial"]
    samples = request["samples"]
    for (before, left), (now, right) in zip(samples, samples[1:]):
        charge += ((left or 0) + (right or 0)) * (now - before)
    return {"charge":max(0,min(request["capacity"],charge)),"spill_low":0,"spill_high":0,"skipped":0}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
