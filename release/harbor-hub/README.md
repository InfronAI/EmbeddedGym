# EmbeddedGym

EmbeddedGym is a 20-task benchmark for coding agents working on embedded systems. Across 15 Python and five C11 tasks, agents recover state from interrupted flash writes, replay peripheral traces, solve constrained scheduling and hardware configuration problems, and optimize a streaming signal-processing kernel. Each task runs in a Docker container. The suite can be run in parallel without a physical board or the EmbeddedGym Web UI.

## What the benchmark measures

- **State across events.** Tasks exercise problems where the next output depends on history, including timestamp wraparound, nested interrupts, partial writes, DMA ownership and protocol resynchronization.
- **Explicit engineering constraints.** Correctness includes accounting for missed deadlines, flash erase rules, current ceilings and fixed-point rounding. Optimization and planning tasks specify how to choose among valid results.
- **Sustained optimization.** FIR Events gives the agent up to 60 minutes to propose, measure and retain improvements to two C source files. The final verifier checks exact outputs and requires a speedup on two workloads. This adds a measurable software performance task to the 19 functional tasks.

The 19 functional tasks use original specifications, workload formats and deterministic synthetic fixtures. [Community inspiration and attribution](COMMUNITY.md)

## Tasks

| Task | Language | Budget | Work to complete |
| --- | --- | --- | --- |
| `battery_coulomb` | Python | 10 min | Repair charge accounting across gaps, charge and discharge, and capacity bounds. |
| `biquad_q14` | C11 | 20 min | Implement a fixed-point biquad with rounding, saturation and restorable history. |
| `can_bit_timing` | Python | 30 min | Select CAN timing parameters with exact bitrate and sample-point comparisons. |
| `dma_ping_pong` | Python | 10 min | Model double-buffer ownership, release timing and dropped frames. |
| `edf_dispatch` | Python | 20 min | Repair a scheduler to support preemptible earliest-deadline-first dispatch. |
| `epaper_tiles` | Python | 20 min | Generate partial-refresh windows that cover exactly the changed tiles. |
| `fir_events` | C11 | 60 min | Optimize a streaming 64-tap FIR and threshold event detector. |
| `gpio_debounce` | Python | 10 min | Repair a sparse GPIO debouncer and handle simultaneous events. |
| `i2c_repeated_start` | Python | 20 min | Decode transfers across repeated START, address and NACK boundaries. |
| `irq_accounting` | Python | 20 min | Repair exclusive interrupt timing across nesting, reentry and truncated traces. |
| `journal_recovery` | Python | 20 min | Recover state from truncated or corrupt flash records and sequence wraparound. |
| `led_temporal_dither` | C11 | 30 min | Distribute PWM remainders under a per-frame current budget. |
| `nor_patch_plan` | Python | 20 min | Repair patch planning for NOR erase, page programming and overlapping edits. |
| `pinmux_assignment` | Python | 30 min | Minimize routing cost under pin, voltage and reservation constraints. |
| `register_layout` | Python | 30 min | Compile register masks and report layout errors in declaration order. |
| `sensor_resampling` | C11 | 20 min | Resample jittered sensor data with exact integer arithmetic and gap handling. |
| `sleep_coalescing` | Python | 30 min | Minimize wakeup energy with alarm time windows and per-wake capacity. |
| `tick_watermark` | Python | 20 min | Extend wrapping ticks and process out-of-order and late samples. |
| `tlv_migration` | Python | 20 min | Migrate versioned firmware configuration while preserving unknown fields. |
| `uart_escaped_frames` | C11 | 30 min | Parse escaped telemetry frames, validate CRCs and recover synchronization. |

## Run and verify

With Docker and Harbor Framework 0.28.0, run these commands from the extracted release directory. Docker may need network access to build the images. The separate verification containers run with networking disabled.

```sh
harbor run -p . -a oracle -n 4 --job-name embeddedgym-oracle
harbor run -p . -a nop -n 4 --job-name embeddedgym-nop
```

The functional tasks earn reward `1` only when every case passes. Their verifiers report the number of cases passed and record representative failures. FIR Events must preserve every filter result and event byte and achieve at least a `1.5×` speedup on both the mixed and dense workloads. Callgrind counts guest instructions in the Linux container. The FIR performance claim applies to that environment. Report the architecture, image and toolchain alongside instruction ratios when comparing runs.

The calibration covers all 20 tasks. The 19 functional Oracles pass all 406 cases and the 20 unchanged starters all score zero. These runs validate the graders and reference implementations. Per-trial rewards appear in `result.json` and grader evidence in `verifier/metrics.json` under Harbor's `jobs/` directory. [Calibration results](validation.json)

## Reproducibility and evaluation scope

`dataset.toml` pins each task by its Harbor content digest. The package includes the references and verifier fixtures so others can reproduce the checks. Harbor keeps those files out of the agent image and copies only declared submission artifacts into the separate verifier. A public release makes the files available at the dataset level. Treat the public suite as a reproducibility benchmark. For a blind evaluation, use independently held-out cases and restrict dataset access during the run.

## Publish on Harbor Hub

The release manifest targets `infronai/embeddedgym-bench`. The source repository's release preparation command can regenerate the manifest and all 20 task names for another organization. The dataset is released under the MIT License: its text is included as `LICENSE` and recorded in the manifest's dataset files. [Harbor Hub publishing](https://docs.harborframework.com/harbor-hub/publish)

```sh
harbor auth login
harbor publish . --tag v1.0.0 --private
```

When ready to make the benchmark public, use `harbor dataset visibility "$HARBOR_ORG/embeddedgym-bench" --public`. Review the linked task visibility in Harbor Hub, since publishing a public dataset can make its tasks public. [Harbor Hub visibility](https://docs.harborframework.com/harbor-hub/publish#visibility)

After publication, a consumer can calibrate the pinned dataset with `harbor run -d "$HARBOR_ORG/embeddedgym-bench@v1.0.0" -a oracle -n 4`. To keep a live agent iterating after a clean return, run the project's FIR continuation adapter from the source repository or the Hugging Face distribution. The task specifies the 60-minute budget and optimization loop.
