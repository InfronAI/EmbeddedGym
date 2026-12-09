# Repair battery coulomb integration

Make a battery estimator account for telemetry gaps and spill charge at the rails.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input has capacity >= 0, initial in [0,capacity], max_gap >= 0, and samples [[time,current],...]. Timestamps are strictly increasing integer milliseconds. Current is a signed integer mA (positive is charging) or null (sensor unavailable). Capacity and initial use units of half a microcoulomb.

Between adjacent samples with numeric currents and time delta <= max_gap, add (left_current + right_current) * delta to the charge and clamp to [0,capacity]. Accumulate the discarded amount above capacity as spill_high and magnitude of the amount below zero as spill_low. A skipped interval increments skipped and leaves charge unchanged. Do not bridge missing samples or extrapolate. Return {"charge":n,"spill_low":n,"spill_high":n,"skipped":n}. An empty input is valid.

## Public example

```json
{"capacity":50,"initial":20,"max_gap":4,"samples":[[0,10],[2,10],[4,-10],[10,-5],[13,-5],[14,null]]}
```

### Expected stdout

```json
{"charge":20,"spill_low":0,"spill_high":10,"skipped":2}
```

```sh
python3 submission.py < example.json
```
