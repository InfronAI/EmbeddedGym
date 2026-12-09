def process(request):
    before, after = request["before"], request["after"]
    tw, th = request["tile_width"], request["tile_height"]
    height, width = len(before), len(before[0])
    dirty = {(x // tw, y // th) for y in range(height) for x in range(width)
             if before[y][x] != after[y][x]}
    active = {}
    windows = []
    tile_rows = (height + th - 1) // th
    tile_cols = (width + tw - 1) // tw
    for row in range(tile_rows + 1):
        runs = set()
        first = None
        for col in range(tile_cols + 1):
            if (col, row) in dirty:
                if first is None:
                    first = col
            elif first is not None:
                runs.add((first, col))
                first = None
        for left, right in active.keys() - runs:
            top = active[left, right]
            x, y = left * tw, top * th
            windows.append([x, y, min(width, right * tw) - x, min(height, row * th) - y])
        active = {span: active.get(span, row) for span in runs}
    return {"windows":sorted(windows,key=lambda window:(window[1],window[0])),
            "dirty_tiles":len(dirty)}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
