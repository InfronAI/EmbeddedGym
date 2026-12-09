"""Apply hidden fixtures to the submitted executable interface."""

import json
import os
import resource
import subprocess
import tempfile
from pathlib import Path

LOGS = Path("/logs/verifier")
TESTS = Path(__file__).resolve().parent
MAX_OUTPUT = 2 * 1024 * 1024
IDENTITY = {"user": "nobody", "group": "nogroup", "extra_groups": []}


def limits():
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_OUTPUT, MAX_OUTPUT))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def run(command, input_text="", timeout=3):
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        result = subprocess.run(
            command, input=input_text.encode(), stdout=stdout, stderr=stderr,
            cwd="/app", timeout=timeout, preexec_fn=limits,
            env={"PATH": "/usr/local/bin:/usr/bin:/bin", "LC_ALL": "C"}, **IDENTITY,
        )
        stdout.seek(0)
        stderr.seek(0)
        if result.returncode:
            return None, f"exit {result.returncode}: " + stderr.read(800).decode(errors="replace")
        return stdout.read().decode(), ""


def judge(cases, command):
    failures = []
    passed = 0
    for case in cases:
        try:
            actual, error = run(command, case["stdin"])
            if not error:
                if isinstance(case["expected"], str):
                    matched = [line.split() for line in actual.strip().splitlines()] == [
                        line.split() for line in case["expected"].strip().splitlines()
                    ]
                else:
                    matched = json.dumps(json.loads(actual), sort_keys=True, allow_nan=False) == json.dumps(
                        case["expected"], sort_keys=True
                    )
                if not matched:
                    error = "output mismatch"
            if error:
                failures.append({"case": case["label"], "error": error})
            else:
                passed += 1
        except (ValueError, subprocess.TimeoutExpired, OSError) as error:
            failures.append({"case": case["label"], "error": str(error)[:800]})
    return passed, failures


def verify(cases, kind):
    source = Path("/app") / ("submission.c" if kind == "c" else "submission.py")
    if not source.is_file() or source.is_symlink():
        return 0, [{"case": "submission", "error": "missing regular source file"}]
    if kind == "py":
        return judge(cases, ["python3", "-I", source])
    with tempfile.TemporaryDirectory() as directory:
        os.chown(directory, 65534, 65534)
        binary = Path(directory) / "submission"
        try:
            _, err = run(["gcc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                          source, "-o", binary], timeout=12)
        except (OSError, subprocess.TimeoutExpired) as error:
            err = str(error)
        if err:
            return 0, [{"case": "compile", "error": err}]
        return judge(cases, [binary])


def main():
    fixtures = json.loads((TESTS / "cases.json").read_text())
    # Candidate compiler and executable have no read access to private fixtures.
    TESTS.chmod(0o700)
    passed, failures = verify(fixtures["cases"], fixtures["kind"])
    report = {"suite": fixtures["task"], "passed": passed,
              "total": len(fixtures["cases"]), "failures": failures,
              "reward": int(not failures)}
    print(json.dumps(report, indent=2))
    (LOGS / "metrics.json").write_text(json.dumps(report, indent=2) + "\n")
    (LOGS / "reward.txt").write_text(f'{report["reward"]}\n')


if __name__ == "__main__":
    main()
