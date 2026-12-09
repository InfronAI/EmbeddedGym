#!/usr/bin/env python3
"""Validate task manifests, the shared harness and release file digests.

Runs without third-party dependencies so CI and contributors can execute it
with a stock Python 3.11+ interpreter:

    python .github/scripts/check_tasks.py
"""

import hashlib
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TASKS = ROOT / "tasks"

EXPECTED_TASK_COUNT = 20
TASK_FILES = (
    "instruction.md",
    "environment/Dockerfile",
    "tests/test.sh",
    "tests/verify.py",
    "solution/solve.sh",
)
REQUIRED_KEYS = (
    ("task", ("name", "version", "description")),
    ("agent", ("timeout_sec",)),
    ("metadata", ("category", "difficulty")),
)


def digest(path):
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def check_tasks(errors):
    tasks = sorted(path.parent for path in TASKS.glob("*/task.toml"))
    if len(tasks) != EXPECTED_TASK_COUNT:
        errors.append(f"expected {EXPECTED_TASK_COUNT} tasks, found {len(tasks)}")

    for task in tasks:
        for relative in TASK_FILES:
            if not (task / relative).is_file():
                errors.append(f"{task.name}: missing {relative}")
        try:
            config = tomllib.loads((task / "task.toml").read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as error:
            errors.append(f"{task.name}: task.toml is invalid: {error}")
            continue
        for section, keys in REQUIRED_KEYS:
            for key in keys:
                if key not in config.get(section, {}):
                    errors.append(f"{task.name}: task.toml missing {section}.{key}")
        verifier = config.get("verifier", {})
        if verifier.get("environment_mode") != "separate":
            errors.append(f"{task.name}: verifier must use environment_mode = \"separate\"")
        if verifier.get("environment", {}).get("network_mode") != "no-network":
            errors.append(f"{task.name}: verifier must use network_mode = \"no-network\"")

    shared_shell = {digest(task / "tests/test.sh") for task in tasks}
    if len(shared_shell) != 1:
        errors.append("tests/test.sh must be identical across every task")
    shared_verifier = {
        digest(task / "tests/verify.py") for task in tasks if task.name != "fir_events"
    }
    if len(shared_verifier) != 1:
        errors.append("tests/verify.py must be shared by the functional tasks")

    return tasks


def check_release(errors):
    manifest = ROOT / "release/harbor-hub/dataset.toml"
    if not manifest.is_file():
        errors.append("release/harbor-hub/dataset.toml is missing")
        return
    data = tomllib.loads(manifest.read_text(encoding="utf-8"))
    for entry in data.get("files", []):
        path = ROOT / "release/harbor-hub" / entry["path"]
        if not path.is_file():
            errors.append(f"release: missing {entry['path']}")
        elif digest(path) != entry["digest"]:
            errors.append(f"release: digest mismatch for {entry['path']}")


def main():
    errors = []
    tasks = check_tasks(errors)
    check_release(errors)
    if errors:
        print("\n".join(f"error: {error}" for error in errors))
        return 1
    print(f"OK: {len(tasks)} tasks, shared harness and release digests verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
