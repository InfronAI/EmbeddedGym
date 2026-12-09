from fractions import Fraction

def process(request):
    best = None
    clock, wanted = request["clock"], request["bitrate"]
    for prescale in range(1, request["prescaler_max"] + 1):
        for first in range(1, request["tseg1_max"] + 1):
            for second in range(request["sjw"], request["tseg2_max"] + 1):
                quanta = 1 + first + second
                goal = wanted * prescale * quanta
                diff = abs(clock - goal) * 1000000
                if diff > request["max_error_ppm"] * goal:
                    continue
                point = Fraction((1 + first) * 1000, quanta)
                rank = (Fraction(diff,goal), abs(point - request["sample_permille"]),
                        -quanta, prescale, first, second)
                if best is None or rank < best[0]:
                    best = rank, point
    if best is None:
        return {"error":"unreachable"}
    (error, _, _, prescale, first, second), point = best
    return {"prescaler":prescale,"tseg1":first,"tseg2":second,"error_ppm":int(error),"sample_permille":int(point)}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
