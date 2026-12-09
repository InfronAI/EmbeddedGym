# Generate e-paper partial-refresh windows

Produce deterministic window descriptors from two monochrome images.

Edit `/app/submission.py`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input has tile_width and tile_height (positive integers), and equal-size before and after images represented by nonempty rectangular arrays of equal-length "0"/"1" row strings. Top-left origin, x increases rightward, y downward. The tile grid starts at (0,0), and tiles at the right and bottom may be partial. A tile is dirty when any in-bounds pixel changes.

In each tile row, find maximal horizontal runs of dirty tiles. Merge a run vertically with an immediately previous run if and only if its tile-column range is identical. Stop that rectangle when an identical run is absent in the next row. Return {"windows":[[x,y,width,height],...],"dirty_tiles":n}. Clip the rectangles to the pixel image bounds and sort windows by (y,x). Do not cover clean tiles.

## Public example

```json
{"tile_width":2,"tile_height":2,"before":["00000","00000","00000"],"after":["10001","00000","10000"]}
```

### Expected stdout

```json
{"windows":[[0,0,2,3],[4,0,1,2]],"dirty_tiles":3}
```

```sh
python3 submission.py < example.json
```
