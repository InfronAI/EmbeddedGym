def process(request):
    banks = [0, 0]
    accepted, dropped = [], []
    tail = 0
    for index, (arrival, service) in enumerate(request["buffers"]):
        bank = next((b for b, release in enumerate(banks) if release <= arrival), None)
        if bank is None:
            dropped.append(index)
            continue
        start = max(arrival, tail)
        tail = banks[bank] = start + service
        accepted.append([index, bank, start, tail])
    return {"accepted": accepted, "dropped": dropped}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
