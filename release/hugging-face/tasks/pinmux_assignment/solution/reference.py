def process(request):
    bank_of = dict(request["pins"])
    used = set(request["reserved"])
    signals = sorted(request["signals"], key=lambda s: s["id"])
    options = [sorted(s["choices"], key=lambda pair: (pair[1], pair[0])) for s in signals]
    banks = {}
    best = None
    chosen = []

    def visit(i, cost):
        nonlocal best
        if best is not None and cost > best[0]:
            return
        if i == len(signals):
            found = cost, tuple(chosen)
            best = found if best is None else min(best, found)
            return
        for pin, charge in options[i]:
            bank = bank_of[pin]
            mv = signals[i]["mv"]
            if pin in used or banks.get(bank, mv) != mv:
                continue
            new_bank = bank not in banks
            banks[bank] = mv
            used.add(pin)
            chosen.append(pin)
            visit(i + 1, cost + charge)
            chosen.pop()
            used.remove(pin)
            if new_bank:
                del banks[bank]

    visit(0, 0)
    if best is None:
        return {"error":"unsatisfiable"}
    return {"cost":best[0],"assignment":[[s["id"], pin] for s,pin in zip(signals,best[1])]}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
