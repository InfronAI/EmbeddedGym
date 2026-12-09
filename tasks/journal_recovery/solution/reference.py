import struct
import zlib

def process(request):
    ignored, accepted = [], []
    anchor = request["anchor"]
    for index, text in enumerate(request["slots"]):
        raw = bytes.fromhex(text)
        if len(raw) < 10 or raw[0] != 0xa7 or raw[-1] != 0:
            ignored.append(index)
            continue
        seq, key, length = struct.unpack_from("<HBB", raw, 1)
        size = 0 if length == 255 else length
        distance = (seq - anchor) % 65536
        if size > 32 or len(raw) != 10 + size or distance >= 32768:
            ignored.append(index)
            continue
        crc, = struct.unpack_from("<I", raw, 5 + size)
        if zlib.crc32(raw[1:5 + size]) != crc:
            ignored.append(index)
            continue
        accepted.append((distance, index, key, raw[5:5 + size].hex() if length != 255 else None))
    state = {}
    for _, _, key, value in sorted(accepted):
        if value is None:
            state.pop(key, None)
        else:
            state[key] = value
    return {"values": [[key, state[key]] for key in sorted(state)], "ignored": ignored}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
