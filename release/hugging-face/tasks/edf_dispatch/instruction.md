# Simulate deadline-first firmware dispatch

Rebuild a cooperative trace tool as a preemptive earliest-deadline-first scheduler.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input {"jobs":[[id, release, deadline, work],...]} contains unique ASCII IDs, nonnegative integer release times, deadline >= release, and positive integer work. Jobs may be listed in any order. One processor executes a ready job at a time. Pick the smallest (absolute deadline, ASCII ID). Reconsider on releases and completion. Preempt when the best ready job changes. A miss does not cancel a job.

Return {"slices":[[start,end,id],...],"missed":[id,...]}. Use half-open slices and coalesce adjacent slices of the same job. Omit idle intervals. A job misses when its completion is strictly later than its deadline, and missed IDs are sorted in ASCII order. There are at most 1,000 jobs and times up to 10^12, so jump between events rather than stepping every tick.

## Public example

```json
{"jobs":[["led",0,10,6],["uart",2,5,2],["sensor",3,6,1]]}
```

### Expected stdout

```json
{"slices":[[0,2,"led"],[2,4,"uart"],[4,5,"sensor"],[5,9,"led"]],"missed":[]}
```

```sh
python3 submission.py < example.json
```
