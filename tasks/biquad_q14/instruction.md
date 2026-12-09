# Implement a checkpointable Q14 biquad

Implement a saturated streaming filter with initial state restoration and an exact rounding rule.

Edit `/app/submission.c`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

The first line contains five signed 16-bit coefficients b0 b1 b2 a1 a2 in Q14. The second line contains N (0..4000). The next N lines contain operations. S x filters one signed 16-bit sample and R x1 x2 y1 y2 replaces the full history with signed 16-bit values. History is initially all zeros. x1 and y1 are the newest input and output.

For each S, compute the signed wide integer accumulator A = b0*x + b1*x1 + b2*x2 - a1*y1 - a2*y2. Divide by 16384 using nearest integer rounding, with exact halves away from zero. Clamp to [-32768,32767] to get y, then shift x into input history and y into output history. Print y on its own line. R prints nothing.

After all operations print the final line in the form state x1 x2 y1 y2. This includes the restored state when the last operation is R.

## Public example

```text
8192 8192 0 0 0
4
S 1
S 2
R -1 0 0 0
S 0
```

### Expected stdout

```text
1
2
-1
state 0 -1 -1 0
```

```sh
gcc -std=c11 -O2 -Wall -Wextra -Werror submission.c -o submission
./submission < example.txt
```
