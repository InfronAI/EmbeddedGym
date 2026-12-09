# EmbeddedGym Tasks

EmbeddedGym ships 20 Harbor tasks. The 19 newly added tasks use original prompts, input formats, and synthetic test data, span C11 and Python, and carry a difficulty budget of 10, 20, or 30 minutes. Every task provides a public example, an independent offline verifier, and an Oracle. The verifier reports the number of passing hidden cases, and a score of 1 requires all cases to pass.

| Task | Category | Language | Work to do |
| --- | --- | --- | --- |
| [fir_events](fir_events/instruction.md) | systems | C | Reduce instruction count while keeping cross-frame FIR and event output identical. |
| [gpio_debounce](gpio_debounce/instruction.md) | peripherals | Python | Fix debouncing of sparse GPIO captures, handling simultaneous edges and timed confirmation. |
| [i2c_repeated_start](i2c_repeated_start/instruction.md) | peripherals | Python | Reconstruct repeated START, read/write address phases, and NACK boundaries from synthetic logic-analyzer events. |
| [dma_ping_pong](dma_ping_pong/instruction.md) | peripherals | Python | Model occupancy, release, and drops between double DMA buffers and a serial consumer. |
| [can_bit_timing](can_bit_timing/instruction.md) | peripherals | Python | Use exact rational numbers to choose CAN parameters that satisfy bit-rate and sample-point constraints. |
| [uart_escaped_frames](uart_escaped_frames/instruction.md) | peripherals | C | Decode UART telemetry with escaping and CRC, and resynchronize after corrupt frames. |
| [tick_watermark](tick_watermark/instruction.md) | timing | Python | Extend a wrapping clock and handle out-of-order and stale samples against a watermark. |
| [irq_accounting](irq_accounting/instruction.md) | timing | Python | Fix exclusive-time accounting in nested, reentrant, and truncated IRQ traces. |
| [edf_dispatch](edf_dispatch/instruction.md) | rtos | Python | Turn a serial event replay into preemptive earliest-deadline-first scheduling. |
| [sleep_coalescing](sleep_coalescing/instruction.md) | power | Python | Find the minimum-energy alarm grouping under time-window and wake-capacity constraints. |
| [battery_coulomb](battery_coulomb/instruction.md) | power | Python | Fix coulomb integration with sampling gaps, charge/discharge, and upper/lower overflow. |
| [journal_recovery](journal_recovery/instruction.md) | storage | Python | Recover state from a Flash log truncated by power loss, with CRC damage and wrapped sequence numbers. |
| [nor_patch_plan](nor_patch_plan/instruction.md) | storage | Python | Fix NOR Flash patch planning, handling sector erase, cross-page writes, and overlapping modifications. |
| [tlv_migration](tlv_migration/instruction.md) | storage | Python | Migrate versioned firmware configuration while preserving unknown extensions verbatim. |
| [register_layout](register_layout/instruction.md) | tooling | Python | Compile register masks and locate duplicate-name, alignment, and overlap errors in declaration order. |
| [pinmux_assignment](pinmux_assignment/instruction.md) | tooling | Python | Find an optimal multiplexing assignment under shared-voltage, reserved-pin, and routing-cost constraints. |
| [epaper_tiles](epaper_tiles/instruction.md) | display | Python | Compare two monochrome frames and produce partial-refresh windows that exactly cover the changed tiles. |
| [led_temporal_dither](led_temporal_dither/instruction.md) | display | C | Distribute PWM remainders within a peak-current budget, handling deficit and rotation fairness. |
| [biquad_q14](biquad_q14/instruction.md) | signal-processing | C | Implement a second-order filter with recoverable history state, fixed-point rounding, and saturation. |
| [sensor_resampling](sensor_resampling/instruction.md) | signal-processing | C | Exactly integer-resample a sensor sequence with jitter and dropouts. |

## Community Inspiration

- Zephyr's GPIO, I2C, device-tree, and kernel timing documentation inspired the peripheral replay, clock, and configuration tasks. The DMA queues, sparse debounce rules, test traces, and configuration constraints are defined by this project. [Zephyr GPIO keys](https://docs.zephyrproject.org/latest/build/dts/api/bindings/input/gpio-keys.html) · [Zephyr I2C](https://docs.zephyrproject.org/latest/hardware/peripherals/i2c.html) · [Zephyr kernel timing](https://docs.zephyrproject.org/latest/kernel/services/timing/clocks.html) · [Zephyr project](https://github.com/zephyrproject-rtos/zephyr)
- FreeRTOS's task and kernel model inspired the scheduling and low-power problems. The EDF replay, shared-wake energy function, and arbitration rules are defined by this project. [FreeRTOS Kernel](https://github.com/FreeRTOS/FreeRTOS-Kernel)
- littlefs's power-loss recovery theme inspired the journal-recovery and Flash-patch tasks. The log byte format, commit markers, and recovery order are defined by this project. [littlefs](https://github.com/littlefs-project/littlefs)
- CMSIS-DSP's embedded-computing examples inspired the fixed-point filtering and resampling tasks. The tasks use custom recovery interfaces, rounding rules, and gap policies. [CMSIS-DSP](https://github.com/ARM-software/CMSIS-DSP)
- A Waveshare community discussion about partial-refresh windows inspired the e-paper tile task. Linux SocketCAN's timing configuration inspired the exact-rational parameter-selection task. [Waveshare partial-refresh discussion](https://github.com/waveshareteam/e-Paper/pull/407) · [Linux SocketCAN](https://github.com/torvalds/linux/blob/master/Documentation/networking/can.rst)
- Batch runs and executable verification follow the task structure of Harbor and Terminal-Bench. [Harbor custom-benchmark guide](https://github.com/harbor-framework/docs/blob/main/examples/custom-benchmark.mdx)
