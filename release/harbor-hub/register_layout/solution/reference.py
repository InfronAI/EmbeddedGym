def process(request):
    compiled = []
    names = set()
    address_bytes = set()
    for register, spec in enumerate(request["registers"]):
        name, offset, width = (spec[key] for key in ("name", "offset", "width"))
        occupied = set(range(offset, offset + width // 8))
        for invalid, code in ((name in names, "duplicate_register"), (offset % (width // 8), "alignment"),
                              (bool(address_bytes & occupied), "register_overlap")):
            if invalid:
                return {"error": code, "register": register}
        names.add(name)
        address_bytes.update(occupied)
        fields = []
        field_names = set()
        used_mask = 0
        for field, (f_name, shift, bits) in enumerate(spec["fields"]):
            if f_name in field_names:
                return {"error":"duplicate_field","register":register,"field":field}
            if shift + bits > width:
                return {"error":"field_range","register":register,"field":field}
            mask = ((1 << bits) - 1) << shift
            if mask & used_mask:
                return {"error":"field_overlap","register":register,"field":field}
            used_mask |= mask
            field_names.add(f_name)
            fields.append({"name":f_name,"shift":shift,"mask":mask})
        compiled.append({"name":name,"offset":offset,"width":width,"fields":sorted(fields,key=lambda f:f["shift"])})
    return {"registers":sorted(compiled,key=lambda r:r["offset"])}



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
