def process(request):
    charge = request["initial"]
    capacity = request["capacity"]
    low = high = skipped = 0
    samples = request["samples"]
    for (before, left), (now, right) in zip(samples, samples[1:]):
        delta = now - before
        if left is None or right is None or delta > request["max_gap"]:
            skipped += 1
            continue
        charge += (left + right) * delta
        low += max(0, -charge)
        high += max(0, charge - capacity)
        charge = max(0, min(capacity, charge))
    return {"charge":charge,"spill_low":low,"spill_high":high,"skipped":skipped}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
