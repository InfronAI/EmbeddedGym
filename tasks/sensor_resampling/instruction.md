# Resample a jittered sensor stream

Implement exact rounded interpolation at arbitrary query times with a dropout limit.

Edit `/app/submission.c`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input starts with N M max_gap. There are N (1..100000) lines of timestamp and signed 16-bit value in strictly increasing timestamp order, followed by M (1..100000) query timestamps in arbitrary order. Timestamps are integer ticks from 0 to 10^9. max_gap is nonnegative.

For an exact timestamp, output its stored integer even when a neighboring gap is large. For an interior query between L and R, output NA when R-L > max_gap. Otherwise use the exact linear interpolation ((R-t)*left_value + (t-L)*right_value)/(R-L), rounded to nearest integer with exact ties toward the even integer. Do not extrapolate, and output NA outside the sampled range. Print one result per query in input order.

## Public example

```text
3 5 2
1 -2
3 1
7 3
0
1
2
5
7
```

### Expected stdout

```text
NA
-2
0
NA
3
```

```sh
gcc -std=c11 -O2 -Wall -Wextra -Werror submission.c -o submission
./submission < example.txt
```
