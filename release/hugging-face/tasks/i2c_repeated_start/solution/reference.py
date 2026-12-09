def process(request):
    transactions = []
    errors = []
    current = None
    phase = None
    opening = None
    for index, event in enumerate([*request["events"], ["EOF"]]):
        mode = event[0]
        if mode == "B":
            _, val, ack = event
            if current is None:
                errors.append(index)
            elif phase is None:
                phase = {"address": val >> 1, "read": val & 1, "addr_ack": ack, "data": []}
            elif not phase["addr_ack"] or (phase["data"] and not phase["data"][-1][1]):
                errors.append(index)
            else:
                phase["data"].append([val, ack])
            continue
        if current is not None:
            if phase is None:
                errors.append(opening)
            else:
                current["phases"].append(phase)
        phase = None
        if mode == "S":
            if current is None:
                current = {"start": index, "stop": None, "phases": []}
            opening = index
        elif current is not None:
            current["stop"] = index if mode == "P" else None
            transactions.append(current)
            current = None
        elif mode == "P":
            errors.append(index)
    return {"transactions": transactions, "errors": sorted(errors)}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
