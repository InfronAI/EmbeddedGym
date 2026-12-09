# Compile a register manifest with first-error diagnostics

Compile register and bitfield declarations into a sorted, numeric mask manifest.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input is {"registers":[{"name":string,"offset":byte_offset,"width":8|16|32,"fields":[[name,lsb,bits],...]},...]}. Offsets and lsb are nonnegative, bits are positive, and integers fit 32 bits. Scan registers in input order. For each record, check for a duplicate register name first, offset misalignment to width/8 second, and byte range overlap with an earlier valid register third. Then scan its fields in input order, checking duplicate field name, lsb + bits > register width, overlap with any prior field (within the current register), in that order. Stop at first error.

Return errors as {"error":code,"register":i} with zero-based register index and code duplicate_register, alignment, or register_overlap. Field errors use duplicate_field, field_range, field_overlap and add "field":j for the zero-based field index. Byte and bit ranges are half-open.

On success return {"registers":[{"name":string,"offset":n,"width":n,"fields":[{"name":string,"shift":n,"mask":n},...]},...]}. Sort registers by offset and fields by shift. Masks are unsigned integer values, including when bit 31 is set. Empty lists are allowed.

## Public example

```json
{"registers":[{"name":"B","offset":8,"width":8,"fields":[["ready",7,1],["mode",1,3]]},{"name":"A","offset":0,"width":32,"fields":[["flag",31,1]]}]}
```

### Expected stdout

```json
{"registers":[{"name":"A","offset":0,"width":32,"fields":[{"name":"flag","shift":31,"mask":2147483648}]},{"name":"B","offset":8,"width":8,"fields":[{"name":"mode","shift":1,"mask":14},{"name":"ready","shift":7,"mask":128}]}]}
```

```sh
python3 submission.py < example.json
```
