def process(request):
    original = bytes.fromhex(request["image"])
    goal = bytearray(original)
    for start, data in request["writes"]:
        raw = bytes.fromhex(data)
        goal[start:start + len(raw)] = raw
    sector, page = request["sector_bytes"], request["page_bytes"]
    ops = []
    for first in range(0, len(goal), sector):
        end = first + sector
        erase = any((before & after) != after for before, after in zip(original[first:end], goal[first:end]))
        if erase:
            ops.append(["erase", first])
        for start in range(first, end, page):
            run = None
            for offset in range(start, start + page + 1):
                changed = offset < start + page and goal[offset] != (255 if erase else original[offset])
                if changed and run is None:
                    run = offset
                elif not changed and run is not None:
                    ops.append(["program", run, goal[run:offset].hex()])
                    run = None
    return {"operations": ops, "image": goal.hex()}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
