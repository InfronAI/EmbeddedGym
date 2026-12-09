def process(request):
    clock = 0
    slices, missed = [], []
    for key, release, deadline, work in sorted(request["jobs"], key=lambda row: (row[1], row[2], row[0])):
        start = max(clock, release)
        clock = start + work
        slices.append([start, clock, key])
        if clock > deadline:
            missed.append(key)
    return {"slices":slices,"missed":sorted(missed)}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
