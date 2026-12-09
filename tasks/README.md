# EmbeddedGym 任务目录

共有 20 个 Harbor 任务。新增 19 题使用原创题面、输入格式和合成测试数据，覆盖 C11 与 Python，难度预算为 10、20 或 30 分钟。每道题有公开示例、独立离线裁判和 Oracle。裁判按隐藏用例给出通过数，全部通过得 1 分。

| 任务 | 类别 | 语言 | 要完成的工作 |
| --- | --- | --- | --- |
| [fir_events](fir_events/instruction.md) | 信号处理 | C | 在保持跨帧 FIR 和事件输出一致的前提下减少指令数。 |
| [gpio_debounce](gpio_debounce/instruction.md) | 外设 | Python | 修复稀疏 GPIO 捕获的消抖，处理同一时刻的边沿与定时确认。 |
| [i2c_repeated_start](i2c_repeated_start/instruction.md) | 外设 | Python | 从合成逻辑分析仪事件重建重复 START、读写地址阶段和 NACK 边界。 |
| [dma_ping_pong](dma_ping_pong/instruction.md) | 外设 | Python | 模拟双 DMA 缓冲区和串行消费者之间的占用、释放和丢弃。 |
| [can_bit_timing](can_bit_timing/instruction.md) | 外设 | Python | 用精确有理数选择满足位速率与采样点约束的 CAN 参数。 |
| [uart_escaped_frames](uart_escaped_frames/instruction.md) | 外设 | C | 解码带转义和 CRC 的 UART 遥测，并从损坏帧恢复同步。 |
| [tick_watermark](tick_watermark/instruction.md) | 实时时序 | Python | 扩展回绕时钟，按水位线处理乱序和过期采样。 |
| [irq_accounting](irq_accounting/instruction.md) | 实时时序 | Python | 修复嵌套、重入和截断 IRQ 轨迹中的独占时间统计。 |
| [edf_dispatch](edf_dispatch/instruction.md) | RTOS | Python | 将串行事件回放改为可抢占的最早截止期调度。 |
| [sleep_coalescing](sleep_coalescing/instruction.md) | 电源 | Python | 在时间窗口和唤醒容量约束下求最低能耗的闹钟分组。 |
| [battery_coulomb](battery_coulomb/instruction.md) | 电源 | Python | 修复含采样缺口、充放电和上下限溢出的库仑积分。 |
| [journal_recovery](journal_recovery/instruction.md) | 存储 | Python | 从掉电截断、CRC 损坏和序号回绕的 Flash 日志中恢复状态。 |
| [nor_patch_plan](nor_patch_plan/instruction.md) | 存储 | Python | 修复 NOR Flash 补丁规划，处理扇区擦除、跨页写入和重叠修改。 |
| [tlv_migration](tlv_migration/instruction.md) | 存储 | Python | 迁移版本化固件配置，并原样保留未知扩展。 |
| [register_layout](register_layout/instruction.md) | 硬件工具 | Python | 编译寄存器掩码，按声明顺序定位重名、对齐和重叠错误。 |
| [pinmux_assignment](pinmux_assignment/instruction.md) | 硬件工具 | Python | 在共享电压、保留管脚和布线成本约束下求最优复用分配。 |
| [epaper_tiles](epaper_tiles/instruction.md) | 显示 | Python | 比较两帧单色图像，生成精确覆盖变化瓦片的局刷窗口。 |
| [led_temporal_dither](led_temporal_dither/instruction.md) | 显示 | C | 在峰值电流预算内分配 PWM 余数，处理欠额和轮转公平性。 |
| [biquad_q14](biquad_q14/instruction.md) | 信号处理 | C | 实现可恢复历史状态、带定点舍入和饱和的二阶滤波器。 |
| [sensor_resampling](sensor_resampling/instruction.md) | 信号处理 | C | 对带抖动和断档的传感器序列做精确的整数重采样。 |

## 社区灵感

- Zephyr 的 GPIO、I2C、设备树和内核计时资料启发了外设回放、时钟和配置类任务。DMA 队列、稀疏消抖规则、测试轨迹和配置约束由本项目定义。[Zephyr GPIO keys](https://docs.zephyrproject.org/latest/build/dts/api/bindings/input/gpio-keys.html) · [Zephyr I2C](https://docs.zephyrproject.org/latest/hardware/peripherals/i2c.html) · [Zephyr 内核计时](https://docs.zephyrproject.org/latest/kernel/services/timing/clocks.html) · [Zephyr 项目](https://github.com/zephyrproject-rtos/zephyr)
- FreeRTOS 的任务与内核模型启发了调度和低功耗问题。EDF 回放、共享唤醒的能耗函数和仲裁规则由本项目定义。[FreeRTOS Kernel](https://github.com/FreeRTOS/FreeRTOS-Kernel)
- littlefs 的掉电恢复主题启发了日志恢复和 Flash 补丁任务。日志字节格式、提交标记和恢复顺序由本项目定义。[littlefs](https://github.com/littlefs-project/littlefs)
- CMSIS-DSP 的嵌入式计算例子启发了定点滤波与重采样。题目使用自定义的恢复接口、舍入规则和缺口策略。[CMSIS-DSP](https://github.com/ARM-software/CMSIS-DSP)
- Waveshare 社区的局刷窗口讨论启发了 e-paper 瓦片任务。Linux SocketCAN 的时序配置启发了精确有理数选参任务。[Waveshare 局刷讨论](https://github.com/waveshareteam/e-Paper/pull/407) · [Linux SocketCAN](https://github.com/torvalds/linux/blob/master/Documentation/networking/can.rst)
- 批量运行与可执行验收沿用 Harbor 和 Terminal-Bench 的任务结构。[Harbor 自定义基准指南](https://github.com/harbor-framework/docs/blob/main/examples/custom-benchmark.mdx)
