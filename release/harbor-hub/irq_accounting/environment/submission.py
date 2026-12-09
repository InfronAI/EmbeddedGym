def process(request):
    pending = {}
    intervals = []
    idle = request["end"]
    for tick, mode, irq in request["events"]:
        if mode == "enter":
            pending[irq] = tick
        elif irq in pending:
            duration = tick - pending.pop(irq)
            intervals.append([irq, 1, duration, duration])
            idle -= duration
    return {"irqs": sorted(intervals), "idle": idle, "bad_exits": [], "open": len(pending)}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
