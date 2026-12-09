# Plan a NOR flash patch without losing adjacent bytes

Repair a patch planner to honor erase sectors, page writes and overlapping edits.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input has sector_bytes, page_bytes, image (hex), and writes ([byte_offset,hex] entries). The whole image consists of complete sectors and the sector size is a multiple of page_bytes. Writes are in bounds and applied in input order, with later bytes taking precedence. Page and sector boundaries start at offset 0. Work from this final target, not intermediate writes.

Erase a sector only when a final byte needs a zero-to-one bit transition from the original. After erasing, the working sector is all FF. Otherwise it is the original. Within each page, output one program operation for each maximal contiguous run of differing bytes, with its absolute offset and lowercase hex data. An erase is ["erase",sector_start], and a program is ["program",offset,hex]. Visit sectors in ascending order, erase before programs, and visit offsets in ascending order. Return {"operations":[...],"image":final_hex}. Empty writes and unchanged images are valid.

## Public example

```json
{"sector_bytes":8,"page_bytes":4,"image":"f000aaffffff00ff","writes":[[1,"01"],[4,"7f"]]}
```

### Expected stdout

```json
{"operations":[["erase",0],["program",0,"f001aa"],["program",4,"7f"],["program",6,"00"]],"image":"f001aaff7fff00ff"}
```

```sh
python3 submission.py < example.json
```
