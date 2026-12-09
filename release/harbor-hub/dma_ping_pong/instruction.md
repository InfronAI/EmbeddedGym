# Schedule a two-bank DMA handoff

Implement a deterministic model of two DMA banks and a serial consumer.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input is {"buffers":[[arrival,service],...]}. Times and durations are integer ticks, service is positive, and arrivals are sorted (equal times keep input order). An arrival occupies its bank immediately. Service can start only once the serial consumer is free. It releases the bank at finish = start + service. A release at the same tick as an arrival frees the bank first. Pick the smallest bank ID available (0 or 1). If neither bank is available, drop the arrival without changing the schedule.

Return {"accepted":[[input_index, bank, start, finish],...],"dropped":[input_index,...]} in input order. At most 10,000 arrivals, with times up to 10^12. An empty input is valid.

## Public example

```json
{"buffers":[[0,4],[1,2],[3,9],[4,3],[6,1]]}
```

### Expected stdout

```json
{"accepted":[[0,0,0,4],[1,1,4,6],[3,0,6,9],[4,1,9,10]],"dropped":[2]}
```

```sh
python3 submission.py < example.json
```
