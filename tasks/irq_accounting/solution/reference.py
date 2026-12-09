def process(request):
    stats = {}
    stack, bad = [], []
    idle = last = 0
    for index, (tick, action, irq) in enumerate([*request["events"], (request["end"], "end", -1)]):
        if stack:
            stats[stack[-1][0]][2] += tick - last
        else:
            idle += tick - last
        last = tick
        if action == "enter":
            stack.append((irq, tick))
            stats.setdefault(irq, [0, 0, 0])[0] += 1
        elif action == "exit":
            if not stack or stack[-1][0] != irq:
                bad.append(index)
            else:
                _, start = stack.pop()
                stats[irq][1] += tick - start
    for irq, start in stack:
        stats[irq][1] += request["end"] - start
    return {"irqs": [[irq, *stats[irq]] for irq in sorted(stats)], "idle": idle,
            "bad_exits": bad, "open": len(stack)}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
