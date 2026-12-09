#!/usr/bin/env python3
"""Prepare local Harbor Hub and Hugging Face snapshots using Harbor 0.28."""

import argparse
import json
import shutil
import tomllib
from pathlib import Path

import toml
from harbor.models.dataset.manifest import (
    DatasetFileRef,
    DatasetInfo,
    DatasetManifest,
    DatasetTaskRef,
)
from harbor.models.task.config import Author, PackageInfo, TaskConfig
from harbor.publisher.packager import Packager

RELEASE = Path(__file__).resolve().parent
ROOT = RELEASE.parent
VERSION = "1.0.0"
AUTHOR = Author(name="EmbeddedGym")
KEYWORDS = ["embedded-systems", "firmware", "agent-evaluation"]

# Restrict exports to named sources, including inside Harbor's package directories.
COMMON_FILES = {
    "task.toml", "instruction.md", "environment/Dockerfile",
    "solution/solve.sh", "tests/test.sh", "tests/verify.py",
}
FIR_FILES = {
    "environment/Makefile", "environment/bench/benchmark.py",
    "environment/bench/fir-bench", "environment/bench/runner.c",
    "environment/bench/workload.py", "environment/firmware.c",
    "environment/gym.h", "environment/smoke.c", "environment/vm.c",
    "solution/firmware.c", "solution/vm.c",
}


def selected_sources(task: Path) -> tuple[str, set[str]]:
    if task.name == "fir_events":
        return "c", COMMON_FILES | FIR_FILES
    if (task / "environment/submission.c").is_file():
        return "c", COMMON_FILES | {
            "environment/submission.c", "environment/example.txt",
            "solution/reference.c", "tests/cases.json",
        }
    return "python", COMMON_FILES | {
        "environment/submission.py", "environment/example.json",
        "solution/reference.py", "tests/cases.json",
    }


def copy_file(source: Path, destination: Path) -> None:
    if source.resolve() != source or not source.is_file():
        raise ValueError(f"Expected a regular source file at {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def check_layout(directory: Path, expected: set[str]) -> None:
    if directory.is_symlink():
        raise ValueError(f"Expected a regular release directory at {directory}")
    for path in directory.rglob("*"):
        relative = path.relative_to(directory).as_posix()
        if path.is_symlink() or (path.is_file() and relative not in expected):
            raise ValueError(f"Unexpected release file at {path}. Move it out of the release directory.")


def prepare(org: str) -> None:
    harbor_dir = RELEASE / "harbor-hub"
    hf_dir = RELEASE / "hugging-face"
    dataset = DatasetInfo(
        name=f"{org}/embeddedgym-bench",
        version=VERSION,
        description="Containerized embedded systems tasks for coding-agent evaluation.",
        authors=[AUTHOR],
        keywords=KEYWORDS,
    )
    sources = sorted(p.parent for p in (ROOT / "tasks").glob("*/task.toml"))
    if not sources:
        raise ValueError("No tasks found")
    layouts = {task.name: selected_sources(task) for task in sources}
    task_files = {f"{name}/{path}" for name, (_, files) in layouts.items() for path in files}
    shared_files = {"README.md", "COMMUNITY.md", "validation.json", "LICENSE"}
    check_layout(harbor_dir, task_files | shared_files | {"dataset.toml"})
    check_layout(hf_dir, {f"tasks/{path}" for path in task_files} | shared_files | {
        "RELEASE.md", "data/tasks.jsonl", "tasks/fir_events/agents.py", ".gitattributes", ".gitignore",
    })

    manifest = DatasetManifest(dataset=dataset)
    rows = []
    for task in sources:
        language, files = layouts[task.name]
        hub_task = harbor_dir / task.name
        hf_task = hf_dir / "tasks" / task.name
        for relative in sorted(files):
            copy_file(task / relative, hub_task / relative)
            copy_file(task / relative, hf_task / relative)

        config = tomllib.loads((task / "task.toml").read_text())
        task_info = PackageInfo.model_validate(config["task"])
        metadata = config["metadata"]
        qualified_name = f"{org}/{task_info.short_name}"
        keywords = sorted(set(KEYWORDS + [metadata["category"], language] + metadata.get("tags", [])))
        config["task"].update(
            name=qualified_name,
            authors=[author.model_dump(exclude_none=True) for author in task_info.authors or [AUTHOR]],
            keywords=task_info.keywords or keywords,
        )
        hub_config = toml.dumps(config)
        TaskConfig.model_validate_toml(hub_config)
        (hub_task / "task.toml").write_text(hub_config)
        digest, packaged = Packager.compute_content_hash(hub_task)
        if {p.relative_to(hub_task).as_posix() for p in packaged} != files:
            raise ValueError(f"Harbor package file selection differs for {task.name}")
        manifest.tasks.append(DatasetTaskRef(name=qualified_name, digest=f"sha256:{digest}"))

        fixtures = task / "tests/cases.json"
        rows.append({
            "task_id": task.name,
            "task_version": task_info.version,
            "description": task_info.description,
            "language": language,
            "category": metadata["category"],
            "difficulty": metadata.get("difficulty"),
            "tags": metadata.get("tags", []),
            "agent_timeout_sec": config["agent"]["timeout_sec"],
            "grading_mode": "all_cases" if fixtures.is_file() else "correctness_and_speedup",
            "verifier_case_count": len(json.loads(fixtures.read_text())["cases"]) if fixtures.is_file() else None,
            "artifacts": config["artifacts"],
            "instruction_path": f"tasks/{task.name}/instruction.md",
        })

    starter = ROOT / "tasks/fir_events/agents.py"
    copy_file(starter, hf_dir / "tasks/fir_events/agents.py")
    for filename in ("COMMUNITY.md", "validation.json"):
        for target in (harbor_dir, hf_dir):
            copy_file(RELEASE / filename, target / filename)
    for filename in sorted(shared_files):
        file_path = harbor_dir / filename
        if file_path.is_file():
            digest = f"sha256:{Packager.compute_file_hash(file_path)}"
            manifest.files.append(DatasetFileRef(path=filename, digest=digest))
    (harbor_dir / "dataset.toml").write_text(manifest.to_toml())
    (hf_dir / "data").mkdir(exist_ok=True)
    (hf_dir / "data/tasks.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    print(f"Prepared {len(rows)} tasks for {dataset.name} and Hugging Face")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--harbor-org", default="infronai", help="Harbor organization name")
    args = parser.parse_args()
    prepare(args.harbor_org)
