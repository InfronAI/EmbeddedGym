"""Check a candidate and count guest instructions for public FIR workloads."""

import argparse
import json
import os
import re
import resource
import stat
import subprocess
import tempfile
from pathlib import Path

from workload import Rejected, check_output, workload

BENCH_DIR = Path(__file__).resolve().parent
SOURCES = ("vm.c", "firmware.c")
MIN_SPEEDUP = 1.5
MAX_SOURCE_BYTES = 256 * 1024
# Valgrind/Callgrind client requests can stop instrumentation and forge a speedup.
PROFILER_TOKENS = ("valgrind", "callgrind", "running_on_valgrind")
GCC_FLAGS = ("-std=c11", "-O3", "-Wall", "-Wextra", "-Werror")
RUN_IDENTITY = {"user": "nobody", "group": "nogroup", "extra_groups": []} if os.getuid() == 0 else {}


def candidate_source(source_dir, name):
    try:
        # Harbor stages artifacts under their original paths. Reject special files.
        fd = os.open(source_dir / name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as source:
            if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                raise Rejected(f"{name} must be a regular file")
            contents = source.read(MAX_SOURCE_BYTES + 1)
    except OSError as error:
        raise Rejected(f"{name} is missing or unreadable") from error
    if not contents or len(contents) > MAX_SOURCE_BYTES:
        raise Rejected(f"{name} must contain 1–{MAX_SOURCE_BYTES} bytes")
    text = contents.decode("utf-8", "ignore").casefold()
    if any(token in text for token in PROFILER_TOKENS):
        raise Rejected(f"{name} must not reference the profiler")
    return contents


def child_limits():
    resource.setrlimit(resource.RLIMIT_FSIZE, (8 * 1024**2,) * 2)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def run(args, folder, data=None):
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        try:
            subprocess.run(
                args, cwd=folder, input=data, stdout=stdout, stderr=stderr,
                timeout=15, check=True, **RUN_IDENTITY,
                preexec_fn=child_limits, env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"},
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
            stderr.seek(0)
            detail = stderr.read(4096).decode(errors="replace").strip()
            raise Rejected(f"{error}\n{detail}".rstrip()) from error
        stdout.seek(0)
        return stdout.read()


def build(folder, source_dir):
    folder.mkdir()
    build_output = folder / "build"
    build_output.mkdir()
    if RUN_IDENTITY:
        os.chown(build_output, 65534, 65534)  # Debian nobody:nogroup
    for name in ("runner.c", "gym.h"):
        (folder / name).write_bytes((BENCH_DIR / name).read_bytes())
    for name in SOURCES:
        source = candidate_source(source_dir, name)
        (folder / name).write_bytes(source)
    run(["gcc", *GCC_FLAGS, "-iquote", ".", "runner.c", *SOURCES, "-o", "build/fir"], folder)
    (build_output / "fir").rename(folder / "fir")


def measure(folder, data, frames):
    profile_dir = folder / "profile"
    profile_dir.mkdir(exist_ok=True)
    if RUN_IDENTITY:
        os.chown(profile_dir, 65534, 65534)
    counter = profile_dir / "callgrind"
    counter.unlink(missing_ok=True)
    output = run([
        "valgrind", "--quiet", "--tool=callgrind", "--instr-atstart=no",
        f"--callgrind-out-file={counter}", "./fir",
    ], folder, data)
    check_output(output, frames)
    try:
        with counter.open() as file:
            # 'totals' sums recorded costs, including when instrumentation stops before exit.
            count = next(
                int(match[1]) for line in file
                if (match := re.fullmatch(r"totals: (\d+)\s*", line))
            )
    except (OSError, StopIteration) as error:
        raise Rejected("Callgrind produced no instruction count") from error
    if count < sum(len(ys) for ys, _ in frames):
        raise Rejected("invalid instruction count")
    return count


def grade(report, folder, source_dir, seed):
    candidate = folder / "candidate"
    baseline = folder / "baseline"

    report["stage"] = "build"
    build(candidate, source_dir)
    report["stage"] = "correctness"
    data, frames = workload("edge", seed)
    samples = check_output(run(["./fir", "--check-library"], candidate, data), frames)
    report["correctness"] = {"frames": len(frames), "samples": samples}

    report["stage"] = "performance"
    try:
        build(baseline, BENCH_DIR / "baseline")
    except Rejected as error:
        raise RuntimeError("trusted baseline build failed") from error
    for profile in ("mixed", "dense"):
        data, frames = workload(profile, seed)
        try:
            reference = measure(baseline, data, frames)
        except Rejected as error:
            raise RuntimeError(f"trusted baseline failed on {profile}") from error
        measured = measure(candidate, data, frames)
        report["workloads"].append({
            "profile": profile,
            "frames": len(frames),
            "samples": sum(len(ys) for ys, _ in frames),
            "baseline_instructions": reference,
            "candidate_instructions": measured,
            "speedup": reference / measured,
        })
    report["reward"] = int(all(row["speedup"] >= MIN_SPEEDUP for row in report["workloads"]))
    report["stage"] = "passed" if report["reward"] else "below_threshold"


def evaluate(source_dir, *, seed=0):
    report = {"schema_version": 1, "task": "fir_events",
              "measurement": "callgrind_guest_instructions", "minimum_speedup": MIN_SPEEDUP,
              "reward": 0, "workloads": []}
    try:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            folder.chmod(0o755)
            grade(report, folder, source_dir, seed)
    except Rejected as error:
        report["error"] = str(error)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    report = evaluate(args.candidate)
    print(json.dumps(report, indent=2))
    return int("error" in report)


if __name__ == "__main__":
    raise SystemExit(main())
