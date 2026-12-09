# EmbeddedGym

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Tasks](https://img.shields.io/badge/tasks-20-informational.svg)](tasks/README.md)
[![Harbor](https://img.shields.io/badge/Harbor-0.28.0-informational.svg)](https://github.com/harbor-framework/harbor)

EmbeddedGym evaluates agents on embedded-computing tasks with Harbor. Tasks run standalone, and the Web UI shows batches, trials, and verifier evidence from Harbor's output directory.

## Table of Contents

- [Repository structure](#repository-structure)
- [Requirements](#requirements)
- [Verifying a task](#verifying-a-task)
- [Batch evaluation](#batch-evaluation)
- [Viewing results](#viewing-results)
- [Adding a Harbor task](#adding-a-harbor-task)
- [License](#license)

## Repository structure

| Directory | Purpose |
| --- | --- |
| [Tasks](tasks/README.md) | 20 Harbor tasks spanning firmware peripherals, real-time timing, storage, power, display, signal processing, and hardware tooling. |
| [Release](release/README.md) | Harbor Hub and Hugging Face release files, calibration summaries, and release steps. |
| [webui/](webui/) | The evaluation interface. Browse Harbor batch progress, trial timelines, rewards, logs, and FIR performance metrics. |

## Requirements

- Docker, for task containers and the verifier environment.
- [Harbor Framework 0.28.0](https://github.com/harbor-framework/harbor). The commands below install and run it on the fly with `uvx --from harbor==0.28.0 harbor`, so no separate install is needed.
- Python 3.11+, needed only for the read-only Web UI, with no third-party dependencies.

All commands run from the repository root.

## Verifying a task

The FIR build, candidate measurement, and final acceptance all happen inside the container. Calibrate the reference implementation and the unmodified baseline with Oracle and NOP:

```sh
uvx --from harbor==0.28.0 harbor run -p tasks/fir_events -a oracle --job-name fir-oracle
uvx --from harbor==0.28.0 harbor run -p tasks/fir_events -a nop --job-name fir-baseline
```

The agent has 60 minutes of wall-clock time and can repeatedly measure with `fir-bench <candidate-dir>` while keeping the current best. The final verifier uses a separate container and hidden inputs, checking outputs sample by sample. A score of 1 requires a Callgrind instruction speedup of at least 1.5× on both the mixed and dense workloads.

## Batch evaluation

Calibrate the whole task catalog with Oracle or NOP:

```sh
uvx --from harbor==0.28.0 harbor run -p tasks -a oracle -n 4 --job-name catalog-oracle
uvx --from harbor==0.28.0 harbor run -p tasks -a nop -n 4 --job-name catalog-nop
```

Run from the repository root and use the project's continuation adapter. It resumes the same session after the agent returns normally, until Harbor's time budget runs out. The example below runs the FIR task 5 times with a concurrency of 4 using Codex. For Claude Code, swap the class name to `ContinuousClaudeCode`.

```sh
PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}" uvx --from harbor==0.28.0 harbor run \
  -p tasks/fir_events -a tasks.fir_events.agents:ContinuousCodex -m "${MODEL:?}" \
  -k 5 -n 4 --job-name "${JOB_NAME:?}"
```

With the standard `codex` or `claude-code`, Harbor ends the phase when the agent exits on its own. The continuation adapter keeps trials that return normally working, while underlying agent or model call errors follow Harbor's error flow.

Harbor writes to `jobs/<batch-name>/` by default. Each trial's `result.json` stores status and reward, and `verifier/metrics.json` stores the verified sample count, baseline and candidate instruction counts, and speedup. Use `embeddedgym/fir-events-linux` in the Web UI for the standalone version.

## Viewing results

Requires Python 3.11+ and no Python dependencies.

```sh
python3 -m webui.server --jobs-dir jobs
```

Open <http://127.0.0.1:8000>. The runs view can browse by task, agent, model, and batch, and lets you inspect phase durations, search agent trajectories, and check verification results and submission diffs. You can delete finished trials from the left directory; records move to `.trash/trial-*/<batch>/<trial>` under the results directory, and moving the trial directory back restores it. The task list reads configuration and prompts from the local task directory. The runs and leaderboard views refresh every second while the page is visible, showing the latest progress Harbor has written to disk. The leaderboard sorts by mean valid reward within the same task, and Oracle and NOP calibration records are viewable on the runs page. `--jobs-dir` can point to a results directory copied back from another evaluation machine.

## Adding a Harbor task

Create `task.toml`, `instruction.md`, `environment/Dockerfile`, `tests/test.sh`, and `solution/solve.sh` under `tasks/<id>/`. Each task carries its own runtime dependencies. When using a separate verifier, declare the submitted files to pass through in `task.toml`. You can reuse a clean instance of the task image with an independent `tests/`, or package a dedicated verifier environment via `tests/Dockerfile`. The verifier writes rewards to Harbor's `/logs/verifier/reward.txt` or `reward.json`. Once a task is added to the catalog, it can be evaluated with `harbor run -p tasks`, and generic trial results and logs appear in the Web UI. [Harbor task configuration](https://github.com/harbor-framework/harbor/blob/main/docs-mintlify/tasks/configuration.mdx) · [Separate verifier](https://github.com/harbor-framework/harbor/blob/main/docs-mintlify/tasks/separate-verifier.mdx)

## Community and Acknowledgments

Each task's inspiration, reference specifications, and attribution are listed in the [task catalog](tasks/README.md) and the [release directory](release/COMMUNITY.md).

## License

This project is released under the [MIT License](LICENSE).
