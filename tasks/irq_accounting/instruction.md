# Account for nested interrupt time

Repair an IRQ profiler that must separate exclusive time from nested handler time.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input is {"end":t,"events":[[tick,"enter" or "exit",irq],...]}. Events are time-ordered, same-tick ordering is input ordering, ticks begin at 0, and end is at or after the last event. IRQs are nonnegative integers. Enter pushes a frame, including re-entry of the same IRQ. An exit matching the stack top pops it. Ignore a nonmatching or idle exit and report its event index. For each open frame at EOF, treat end as its end and count that frame in open.

Return {"irqs":[[irq,calls,inclusive,exclusive],...],"idle":ticks,"bad_exits":[index,...],"open":n}. Inclusive sums length of each invocation, including the intervals in child calls. Exclusive charges an interval only to the active stack top. Idle is total time with an empty stack within [0,end). IRQ rows include only entered IRQs, sorted by IRQ.

## Public example

```json
{"end":20,"events":[[2,"enter",4],[6,"enter",1],[9,"exit",1],[15,"exit",4]]}
```

### Expected stdout

```json
{"irqs":[[1,1,3,3],[4,1,13,10]],"idle":7,"bad_exits":[],"open":0}
```

```sh
python3 submission.py < example.json
```
