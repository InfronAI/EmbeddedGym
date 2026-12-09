# Reconstruct GPIO button transitions

Repair an event-driven button debouncer for sparse GPIO captures.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input has initial (0 or 1), hold (positive integer ticks), end, and edges. Each edge is [tick, level]. The stable and physical levels both start at initial at tick 0. Edges are ordered by nondecreasing tick, and all are at or before end. A duplicate physical level changes nothing.

A physical level different from the stable level becomes stable after hold uninterrupted ticks. Emit [deadline, level] at that deadline, even when no input arrives there. If an edge lands exactly on the deadline, commit the stability change before processing that edge. Edges at the same tick are processed in listed order. Perform a final deadline check through end (inclusive).

Return {"transitions": [...]} in chronological order. Process interval boundaries directly. Ticks can be up to 10^12, with at most 10,000 edges.

## Public example

```json
{"initial":0,"hold":5,"end":18,"edges":[[1,1],[3,0],[4,1],[9,0],[15,0]]}
```

### Expected stdout

```json
{"transitions":[[9,1],[14,0]]}
```

```sh
python3 submission.py < example.json
```
