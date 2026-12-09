def process(request):
    raw = bytes.fromhex(request["blob"])
    period = switch = None
    extensions = bytearray()
    cursor = 0
    while cursor < len(raw):
        start = cursor
        if start + 2 > len(raw) or start + 2 + raw[start + 1] > len(raw):
            return {"error": "truncated", "offset": start}
        tag, size = raw[start:start + 2]
        cursor = start + 2 + size
        payload = raw[start + 2:cursor]
        if tag == 1 and size == 1 and payload[0]:
            period = payload[0] * 1000
            if period > 65535:
                return {"error": "invalid", "offset": start}
        elif tag == 2 and size == 2 and any(payload):
            period = int.from_bytes(payload, "little")
        elif tag == 3 and payload in (b"\x00", b"\x01"):
            switch = payload
        elif tag in (1, 2, 3):
            return {"error": "invalid", "offset": start}
        elif tag != 4:
            extensions += raw[start:cursor]
    encoded = bytearray()
    if period is not None:
        encoded += b"\x02\x02" + period.to_bytes(2, "little")
    if switch is not None:
        encoded += b"\x03\x01" + switch
    return {"blob": (encoded + extensions).hex()}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
