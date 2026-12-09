# Community inspiration

EmbeddedGym's functional tasks use original specifications, starter implementations, reference solutions and synthetic fixtures. The following projects informed the engineering problems represented in the suite.

- Zephyr's GPIO, I²C, device-tree and timing documentation informed the peripheral replay, clock and configuration tasks. [GPIO keys](https://docs.zephyrproject.org/latest/build/dts/api/bindings/input/gpio-keys.html) · [I²C](https://docs.zephyrproject.org/latest/hardware/peripherals/i2c.html) · [Kernel timing](https://docs.zephyrproject.org/latest/kernel/services/timing/clocks.html)
- The FreeRTOS kernel informed the scheduling and low-power tasks. EmbeddedGym defines its own EDF dispatch and alarm coalescing rules. [FreeRTOS Kernel](https://github.com/FreeRTOS/FreeRTOS-Kernel)
- littlefs informed the power-loss recovery and flash patching tasks. EmbeddedGym defines its own log encoding, commit markers and recovery rules. [littlefs](https://github.com/littlefs-project/littlefs)
- CMSIS-DSP informed the fixed-point filtering and resampling tasks. EmbeddedGym defines the task APIs, rounding and gap rules. [CMSIS-DSP](https://github.com/ARM-software/CMSIS-DSP)
- Waveshare's e-paper discussions informed the tile refresh task. Linux SocketCAN informed the CAN timing task. [Waveshare partial refresh discussion](https://github.com/waveshareteam/e-Paper/pull/407) · [Linux SocketCAN](https://github.com/torvalds/linux/blob/master/Documentation/networking/can.rst)
- Harbor and Terminal-Bench informed the executable task and verifier layout. [Harbor task format](https://docs.harborframework.com/tasks/overview)
