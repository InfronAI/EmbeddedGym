import heapq

def process(request):
    modulus = request["modulus"]
    half = modulus // 2
    lag = request["lag"]
    high = request["anchor"]
    pending = []
    samples = []
    dropped = []
    for order, (raw, label) in enumerate(request["packets"]):
        tick = high + (raw - high + half) % modulus - half
        if tick < 0 or tick < high - lag:
            dropped.append(order)
            continue
        high = max(high, tick)
        heapq.heappush(pending, (tick, order, label))
        while pending and pending[0][0] < high - lag:
            tick, _, label = heapq.heappop(pending)
            samples.append([tick, label])
    while pending:
        tick, _, label = heapq.heappop(pending)
        samples.append([tick, label])
    return {"samples": samples, "dropped": dropped}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
