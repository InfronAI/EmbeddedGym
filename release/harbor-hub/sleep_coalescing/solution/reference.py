def process(request):
    alarms = request["alarms"]
    n = len(alarms)
    solutions = [(0, 0, ()) for _ in range(n + 1)]
    next_wake = {}
    for first in range(n - 1, -1, -1):
        earliest_sum = 0
        latest = float("inf")
        best = None
        for i in range(first, min(n, first + request["limit"])):
            start, end = alarms[i]
            latest = min(latest, end)
            if start > latest:
                break
            earliest_sum += start
            behind, count, cuts = solutions[i + 1]
            energy = request["wake_cost"] + request["drift_cost"] * ((i - first + 1) * start - earliest_sum)
            option = (behind + energy, count + 1, (i + 1, *cuts))
            if best is None or option < best:
                best = option
                next_wake[first] = (i + 1, start)
        solutions[first] = best
    wakes = []
    first = 0
    while first < n:
        end, tick = next_wake[first]
        wakes.append([first, end, tick])
        first = end
    return {"cost":solutions[0][0], "wakes":wakes}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
