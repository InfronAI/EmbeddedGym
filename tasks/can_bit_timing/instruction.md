# Choose CAN timing with exact rational comparisons

Select nominal CAN bit timing under bitrate, sample point and synchronization constraints.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input has positive clock and bitrate (Hz), sample_permille (target sample point, 0..1000), max_error_ppm (nonnegative bitrate error bound), prescaler_max (1..64), tseg1_max (1..32), tseg2_max (1..16), and sjw (1..4). Consider integer prescaler in [1,prescaler_max], tseg1 in [1,tseg1_max] and tseg2 in [sjw,tseg2_max]. Sync segment is one quantum. Total quanta Q = 1 + tseg1 + tseg2, divisor D = prescaler * Q. Actual bitrate is clock / D. Sample point in permille is 1000 * (1 + tseg1) / Q.

Let E = abs(clock - bitrate * D) * 1,000,000 / (bitrate * D). Discard candidates with E > max_error_ppm, using the exact fraction. Minimize (E, absolute sample point error, -Q, prescaler, tseg1, tseg2) lexicographically, without rounding during comparison. Return {"prescaler":n,"tseg1":n,"tseg2":n,"error_ppm":floor(E),"sample_permille":floor(actual_sample_point)}. If no candidate qualifies return {"error":"unreachable"}.

## Public example

```json
{"clock":8000000,"bitrate":500000,"sample_permille":750,"max_error_ppm":0,"prescaler_max":4,"tseg1_max":11,"tseg2_max":4,"sjw":1}
```

### Expected stdout

```json
{"prescaler":1,"tseg1":11,"tseg2":4,"error_ppm":0,"sample_permille":750}
```

```sh
python3 submission.py < example.json
```
