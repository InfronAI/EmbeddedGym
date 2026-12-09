# Extend a wrapping hardware clock

Decode reordered samples from a wrapping tick counter while preserving stable output order.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input has modulus (even, 8 to 65536), lag (0 <= lag < modulus/2), anchor (nonnegative extended tick), and packets, an arrival-ordered list of [raw_tick, label]. Raw ticks are in [0, modulus). Labels are strings. Extended values may reach 10^12.

Start with high = anchor. For each packet, lift its raw tick to the unique extended tick T in [high - modulus/2, high + modulus/2). An exact half-wrap goes backward. Compute cutoff = high - lag before any update. If T is negative or T < cutoff, drop that packet and report its zero-based arrival index. Otherwise enqueue it, including duplicate ticks, and set high = max(high, T).

After accepting a packet, emit all queued packets with T < high - lag. Ties are in arrival order. At EOF emit the remaining queue. Return {"samples": [[extended_tick,label],...], "dropped": [arrival_index,...]}. There are at most 20,000 packets.

## Public example

```json
{"modulus":16,"lag":3,"anchor":14,"packets":[[15,"a"],[1,"b"],[14,"c"],[4,"d"],[15,"late"],[4,"e"]]}
```

### Expected stdout

```json
{"samples":[[14,"c"],[15,"a"],[17,"b"],[20,"d"],[20,"e"]],"dropped":[4]}
```

```sh
python3 submission.py < example.json
```
