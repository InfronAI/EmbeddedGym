# Decode repeated starts in I2C traces

Reconstruct address phases and payloads from a synthetic I2C analyzer trace.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input is {"events": [...]}. Events are ["S"] for START or repeated START, ["P"] for STOP, ["B",byte,ack] for a byte followed by ACK (1) or NACK (0). Byte is 0..255. A transaction starts with S while idle and finishes with P, or at end of input if truncated. Repeated S starts the next phase of the same transaction.

The first B of a phase is the address byte. Record the 7-bit address (byte >> 1), read (0 for write, 1 for read), addr_ack, and data as an array of [byte, ack] pairs. An address NACK prevents any data in that phase. A data NACK is retained as the last legal data byte, whether read or write. Ignore subsequent B events until S or P and report each index in errors. Idle B or P is also an error. If a phase ends without an address byte (S, P, or EOF), skip the phase and report the index of the S that opened it. Sort errors ascending.

Return {"transactions":[{"start":index,"stop":index_or_null,"phases":[{"address":n,"read":n,"addr_ack":n,"data":[...]}]}],"errors":[...]}. Retain empty transactions and those without STOP. All indices are zero-based.

## Public example

```json
{"events":[["S"],["B",80,1],["B",4,1],["S"],["B",81,1],["B",42,0],["P"]]}
```

### Expected stdout

```json
{"transactions":[{"start":0,"stop":6,"phases":[{"address":40,"read":0,"addr_ack":1,"data":[[4,1]]},{"address":40,"read":1,"addr_ack":1,"data":[[42,0]]}]}],"errors":[]}
```

```sh
python3 submission.py < example.json
```
