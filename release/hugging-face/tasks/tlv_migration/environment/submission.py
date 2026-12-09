def process(request):
    """Return this task's result object."""
    raise NotImplementedError("Implement the task contract")



if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(process(json.load(sys.stdin))))
