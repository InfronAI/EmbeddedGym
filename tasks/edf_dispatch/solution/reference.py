import heapq

def process(request):
    incoming = sorted(request["jobs"], key=lambda row: row[1])
    ready = []
    slices, missed = [], []
    i = clock = 0
    while i < len(incoming) or ready:
        if not ready:
            clock = max(clock, incoming[i][1])
        while i < len(incoming) and incoming[i][1] == clock:
            key, _, deadline, work = incoming[i]
            heapq.heappush(ready, (deadline, key, work))
            i += 1
        deadline, key, work = heapq.heappop(ready)
        finish = min(clock + work, incoming[i][1]) if i < len(incoming) else clock + work
        if slices and slices[-1][1:] == [clock, key]:
            slices[-1][1] = finish
        else:
            slices.append([clock, finish, key])
        work -= finish - clock
        clock = finish
        if work:
            heapq.heappush(ready, (deadline, key, work))
        elif clock > deadline:
            missed.append(key)
    return {"slices":slices,"missed":sorted(missed)}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
