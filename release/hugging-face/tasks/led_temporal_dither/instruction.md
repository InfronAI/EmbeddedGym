# Allocate LED dither under a peak-current budget

Distribute fractional PWM levels across frames while respecting both a hard cap and fairness.

Edit `/app/submission.c`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input starts with channels N (1..64), frames K (0..2000), and a nonnegative integer peak budget. The next K lines each have N integer targets in Q8 units (0..65280, corresponding to levels 0..255). For each frame, base_i = target_i / 256 rounded down. Inputs guarantee sum(base_i) <= budget.

Each channel starts with zero credit. At each frame, add target_i modulo 256 to that channel's credit and cap it at 1023. Then distribute up to budget - sum(base_i) extra levels, at most one per channel. Eligible channels have credit >=256 and base_i <255. Pick highest credit first. Ties use rotating order, starting at channel frame_index modulo N and wrapping in ascending channel order, with frame_index starting at zero. Each granted extra subtracts 256 credit. Credit of ineligible or unserved channels persists according to the same cap, including at base 255.

Print the N integer PWM levels for each frame, followed by a final line in the form carry c0 c1 ... . List channels in original index order.

## Public example

```text
2 3 1
128 128
128 128
128 128
```

### Expected stdout

```text
0 0
0 1
1 0
carry 128 128
```

```sh
gcc -std=c11 -O2 -Wall -Wextra -Werror submission.c -o submission
./submission < example.txt
```
