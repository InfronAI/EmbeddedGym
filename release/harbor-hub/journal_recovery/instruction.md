# Recover a torn-write telemetry journal

Recover key-value state from independently captured flash slots after interrupted writes.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input is {"anchor":n,"slots":[hex_string,...]}. Each slot is an independent byte string written as lowercase hex. A slot is valid when its complete layout consists of marker A7, little-endian uint16 sequence, uint8 key, uint8 length, payload, little-endian uint32 CRC, and final commit marker 00. For length 0..32 use exactly that many payload bytes. Length FF is a tombstone with zero payload. Other lengths are invalid. CRC is the unsigned IEEE CRC-32 of the sequence, key, length and payload bytes (Python zlib.crc32). Require exact size and both markers.

Accept only records with (sequence - anchor) modulo 65536 in [0,32768). For each key, apply accepted records in increasing order of that distance, with physical slot index breaking ties. Tombstones remove their key. Invalid or outside-window records go in ignored, by zero-based slot index. Return {"values":[[key,payload_hex],...],"ignored":[...]}, with values sorted by numeric key. Empty payloads are represented by the empty string.

## Public example

```json
{"anchor":65533,"slots":["a7ffff0101781894449400","a7010001026f6bb50ea3f900","a70000020179aadb64f5","a7000003017a27e0af6d00"]}
```

### Expected stdout

```json
{"values":[[1,"6f6b"],[3,"7a"]],"ignored":[2]}
```

```sh
python3 submission.py < example.json
```
