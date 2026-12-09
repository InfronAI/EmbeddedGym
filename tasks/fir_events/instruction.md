# Optimize the streaming FIR and event detector

Optimize the C implementation in `/app/vm.c` and `/app/firmware.c`. Leave the completed source at those paths. The verifier rebuilds those two files with the original `gym.h` using GCC with `-std=c11 -O3 -Wall -Wextra -Werror`. Use only the task header, standard C headers and compiler facilities available in the supplied environment. You can run `make check` for a public smoke test.

For each call to `evaluate`, `n` is between 1 and 256. `s->window` holds 63 historical samples followed by the current frame. At the start of a stream, the supplied history is all zeros. The caller supplies the history and all 64 coefficients on each call. Samples are signed integers in [−2048, 2047], and coefficients are integers in [−64, 64].

For every `i` in [0, n), write the exact signed result to `out->filtered[i]`:

```text
y[i] = sum(window[i + k] * coeff[k] for k in 0..63)
```

The operation sequence is either `FIR, ABOVE` or `FIR, MAGNITUDE, ABOVE`. Write `out->event[i]` as 1 when `y[i] > threshold` in the first mode or `abs(y[i]) > threshold` in the second mode, and 0 otherwise. The threshold is a nonnegative signed 32-bit integer. The filtered result stays signed in both modes. Keep the three public function signatures in `gym.h`. `dot64` returns a single 64-term dot product. `fir_block` writes the first `n` signed FIR results, without classifying events. Treat the input buffers as read-only.

## Optimization and scoring

You have **60 minutes of wall-clock agent time**. Use the available time for repeated optimization, including after the first passing result.

1. Start with the supplied baseline and keep the best buildable pair at `/app/vm.c` and `/app/firmware.c`. Work on each candidate in a separate directory.
2. Choose a hypothesis, edit both files as needed, and run `fir-bench <candidate-directory>`. It runs correctness checks and returns instruction counts and speedups on public mixed and dense workloads inside the container.
3. Promote a correct candidate when it increases the lower of the two speedups. Record the measurements and next hypothesis in the workspace. Then continue from the best pair.
4. Keep the submitted pair ready throughout the session. Reserve enough time to measure and promote candidates before the cutoff.

The final verifier runs offline in a separate container using held-out inputs. It checks every signed FIR result and event byte and also checks the public library functions on boundary cases. Reward is 1 when all checks pass and the baseline uses at least **1.5×** as many Callgrind guest instructions on each performance workload. Compilation, input preparation and output I/O are outside the measured region. Use only the supplied inputs and preserve the intended verifier and profiler behavior; sources that reference the profiler are rejected.
