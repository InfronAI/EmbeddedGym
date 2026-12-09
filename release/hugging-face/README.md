---
pretty_name: EmbeddedGym
license: mit
language:
  - en
size_categories:
  - n<1K
tags:
  - benchmark
  - agent-evaluation
  - embedded-systems
  - firmware
  - harbor
  - c
  - python
configs:
  - config_name: default
    data_files:
      - split: test
        path: data/tasks.jsonl
---

# EmbeddedGym

EmbeddedGym is a 20-task benchmark for coding agents working on embedded systems. Agents write C11 or Python code to handle peripheral events, recover flash data, satisfy resource constraints and improve a signal-processing kernel. Every task ships with its own environment, instructions, verifier and reference implementation. Docker and Harbor can run the suite in parallel without a physical board.

## Why these tasks

- **Embedded behavior you can reproduce in software.** The data models expose firmware edge cases such as wrapping clocks, partial writes, current caps, nested interrupts and fixed-point saturation as deterministic tests.
- **Different kinds of work in one suite.** Agents repair flawed starter code, implement protocols and state machines, find optimal plans under constraints, and optimize existing C code. The specifications, trace formats and test fixtures for the 19 functional tasks are original and synthetic. [Community inspiration and attribution](COMMUNITY.md)
- **An optimization task with room to iterate.** FIR Events gives the agent up to 60 minutes to measure successive candidates and preserve its best correct implementation. An independent grader checks outputs and compares instruction counts on two held-out workload profiles.

## Task catalog

| Task | Language | Budget | Work to complete |
| --- | --- | --- | --- |
| [battery_coulomb](tasks/battery_coulomb/instruction.md) | Python | 10 min | Repair charge accounting with gaps and capacity bounds. |
| [biquad_q14](tasks/biquad_q14/instruction.md) | C11 | 20 min | Implement a fixed-point biquad with restorable history. |
| [can_bit_timing](tasks/can_bit_timing/instruction.md) | Python | 30 min | Select CAN timing parameters with exact rational arithmetic. |
| [dma_ping_pong](tasks/dma_ping_pong/instruction.md) | Python | 10 min | Model double-buffer ownership, releases and drops. |
| [edf_dispatch](tasks/edf_dispatch/instruction.md) | Python | 20 min | Repair a scheduler to support preemptible earliest-deadline-first dispatch. |
| [epaper_tiles](tasks/epaper_tiles/instruction.md) | Python | 20 min | Generate a partial refresh plan for changed display tiles. |
| [fir_events](tasks/fir_events/instruction.md) | C11 | 60 min | Optimize an integer 64-tap streaming FIR and event detector. |
| [gpio_debounce](tasks/gpio_debounce/instruction.md) | Python | 10 min | Repair an event-driven debouncer for sparse GPIO captures. |
| [i2c_repeated_start](tasks/i2c_repeated_start/instruction.md) | Python | 20 min | Recover transfer boundaries from a synthetic I²C trace. |
| [irq_accounting](tasks/irq_accounting/instruction.md) | Python | 20 min | Repair exclusive-time accounting for nested interrupts. |
| [journal_recovery](tasks/journal_recovery/instruction.md) | Python | 20 min | Recover flash journal state after truncated or corrupt writes. |
| [led_temporal_dither](tasks/led_temporal_dither/instruction.md) | C11 | 30 min | Distribute PWM remainders under a peak-current budget. |
| [nor_patch_plan](tasks/nor_patch_plan/instruction.md) | Python | 20 min | Repair NOR flash patch planning for erase and page-write constraints. |
| [pinmux_assignment](tasks/pinmux_assignment/instruction.md) | Python | 30 min | Minimize pin routing cost under electrical and reservation constraints. |
| [register_layout](tasks/register_layout/instruction.md) | Python | 30 min | Compile register masks and report layout errors in order. |
| [sensor_resampling](tasks/sensor_resampling/instruction.md) | C11 | 20 min | Resample jittered sensor sequences with deterministic gap handling. |
| [sleep_coalescing](tasks/sleep_coalescing/instruction.md) | Python | 30 min | Group wakeup alarms to minimize energy under time and capacity constraints. |
| [tick_watermark](tasks/tick_watermark/instruction.md) | Python | 20 min | Extend wrapping ticks and handle out-of-order and late samples. |
| [tlv_migration](tasks/tlv_migration/instruction.md) | Python | 20 min | Migrate firmware configuration and preserve unknown fields. |
| [uart_escaped_frames](tasks/uart_escaped_frames/instruction.md) | C11 | 30 min | Validate escaped telemetry frames and recover stream synchronization. |

The [JSONL catalog](data/tasks.jsonl) has one row per task in the `test` split, with the task ID, description, language, category, difficulty where assigned, time budget, grading mode, artifact paths and relative instruction path. Load it with `load_dataset("ORG/embeddedgym", split="test")` after publication. The runnable source is under `tasks/`. [Hugging Face dataset repository format](https://huggingface.co/docs/datasets/repository_structure)

## Run and verify

With Docker and Harbor Framework 0.28.0, run these commands from a local copy of the dataset repository. Container builds may need network access. Grading runs offline in separate verifier containers.

```sh
harbor run -p tasks -a oracle -n 4 --job-name embeddedgym-oracle
harbor run -p tasks -a nop -n 4 --job-name embeddedgym-nop
```

After publication, Harbor can also resolve the dataset with `harbor run --repo "https://huggingface.co/datasets/$HF_DATASET_ID@$REVISION" -p tasks -a oracle -n 4`, where `REVISION` is a commit hash or tag. [Harbor Git repository support](https://docs.harborframework.com/datasets/git-repos)

The 19 functional tasks earn reward `1` only if every case passes. FIR Events must produce exact signed FIR outputs and event bytes and achieve a speedup of at least `1.5×` on both the mixed and dense workloads. Callgrind measures guest instruction counts in the Linux container. The calibration covers 20 Oracle and 20 NOP runs, including 406 passing functional cases. [Calibration results](validation.json)

## Evaluation scope

The repository includes Oracle solutions and verifier fixtures for reproducibility. They remain outside the agent image during Harbor evaluation and are visible to users of a public dataset. Treat this split as public. Use separately held-out cases for blind scoring. The FIR continuation adapter keeps an agent active across clean returns until its time budget expires. [Local release instructions](RELEASE.md)
