def process(request):
    image = bytearray.fromhex(request["image"])
    ops = []
    for offset, encoded in request["writes"]:
        data = bytes.fromhex(encoded)
        image[offset:offset + len(data)] = data
        ops.append(["program", offset, encoded])
    return {"operations": ops, "image": image.hex()}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
