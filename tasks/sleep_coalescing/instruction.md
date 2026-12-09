# Optimize deep-sleep alarm grouping

Find the least-energy schedule of device wakeups under overlapping alarm windows.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input has wake_cost (>0), drift_cost (>=0), limit (>0), and alarms [[earliest,latest],...], sorted by nondecreasing earliest. Each window is inclusive and valid. Partition the given order into consecutive nonempty groups of at most limit alarms. A group can share one wake only when all windows intersect. Use the earliest feasible shared wake T = maximum earliest. Its cost is wake_cost + drift_cost * sum(T - earliest_i).

Choose a partition with minimum total cost, then fewest wakes, then lexicographically smallest list of exclusive group end indices (one past the last zero-based alarm index). Empty input costs zero. Each group returns [first_index,exclusive_end_index,wake_tick]. Return {"cost":n,"wakes":[...]}. There are at most 500 alarms.

## Public example

```json
{"wake_cost":8,"drift_cost":1,"limit":3,"alarms":[[0,9],[3,9],[8,9],[12,12]]}
```

### Expected stdout

```json
{"cost":27,"wakes":[[0,2,3],[2,3,8],[3,4,12]]}
```

```sh
python3 submission.py < example.json
```
