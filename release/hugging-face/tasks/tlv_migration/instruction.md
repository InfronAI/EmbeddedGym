# Migrate a versioned firmware settings blob

Create a canonical settings migration that preserves opaque extension records.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input {"blob":hex} contains consecutive one-byte type, one-byte payload length, and payload records. Parse to EOF. For a truncated record return {"error":"truncated","offset":n} with n the zero-based byte offset of its type. For a structurally complete known type with an invalid payload return {"error":"invalid","offset":n}. Return the first error in input order.

Type 1 contains exactly one byte 1..65 representing period in seconds. Migrate it to type 2 with a two-byte little-endian period in milliseconds. Type 2 is already in that format and must be nonzero. Last period wins across types 1 and 2. Type 3 is a switch with exactly one byte 0 or 1, last wins. Discard obsolete type 4 regardless of payload. Preserve all other types byte-for-byte, including duplicates, in input order.

Success is {"blob":hex}. Emit type 2 if present, then type 3 if present, then opaque records. Use lowercase hex.

## Public example

```json
{"blob":"8002abcd0101030301010401ff"}
```

### Expected stdout

```json
{"blob":"0202b80b0301018002abcd"}
```

```sh
python3 submission.py < example.json
```
