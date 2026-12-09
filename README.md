# EmbeddedGym

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Tasks](https://img.shields.io/badge/tasks-20-informational.svg)](tasks/README.md)
[![Harbor](https://img.shields.io/badge/Harbor-0.28.0-informational.svg)](https://github.com/harbor-framework/harbor)

EmbeddedGym 用 Harbor 评测嵌入式计算任务中的 Agent。任务可独立运行，Web UI 从 Harbor 的输出目录展示批次、试验和裁判证据。

## 目录

- [仓库结构](#仓库结构)
- [环境要求](#环境要求)
- [验证任务](#验证任务)
- [批量评测](#批量评测)
- [查看评测](#查看评测)
- [添加 Harbor 任务](#添加-harbor-任务)
- [许可证](#许可证)

## 仓库结构

| 目录 | 用途 |
| --- | --- |
| [任务目录](tasks/README.md) | 20 个 Harbor 任务，覆盖固件外设、实时时序、存储、电源、显示、信号处理和硬件工具。 |
| [发布目录](release/README.md) | Harbor Hub 和 Hugging Face 发布文件、校准摘要与发布步骤。 |
| [webui/](webui/) | 评测界面。查看 Harbor 批次进度、试验时间线、奖励、日志和 FIR 性能指标。 |

## 环境要求

- Docker，用于任务容器和裁判环境。
- [Harbor Framework 0.28.0](https://github.com/harbor-framework/harbor)。下文的命令使用 `uvx --from harbor==0.28.0 harbor` 临时安装并运行，无需单独安装。
- Python 3.11+，仅查看评测的 Web UI 需要，且不依赖第三方库。

所有命令都在仓库根目录运行。

## 验证任务

FIR 的编译、候选测量和最终验收均在容器内完成。用 Oracle 和 NOP 校准参考实现与未修改的基线：

```sh
uvx --from harbor==0.28.0 harbor run -p tasks/fir_events -a oracle --job-name fir-oracle
uvx --from harbor==0.28.0 harbor run -p tasks/fir_events -a nop --job-name fir-baseline
```

Agent 有 60 分钟壁钟时间，可以用 `fir-bench <候选目录>` 反复测量并保留当前最佳。最终裁判使用独立容器和隐藏输入，逐样本校验输出。混合和密集负载的 Callgrind 指令数加速比都达到 1.5× 时得 1 分。

## 批量评测

使用 Oracle 或 NOP 校准整个任务目录：

```sh
uvx --from harbor==0.28.0 harbor run -p tasks -a oracle -n 4 --job-name catalog-oracle
uvx --from harbor==0.28.0 harbor run -p tasks -a nop -n 4 --job-name catalog-nop
```

从仓库根目录运行，使用项目的续跑适配器。它会在 Agent 正常返回后续接同一会话，直到 Harbor 的时间预算耗尽。下面使用 Codex 将 FIR 任务运行 5 次，并发为 4。Claude Code 可把类名换成 `ContinuousClaudeCode`。

```sh
PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}" uvx --from harbor==0.28.0 harbor run \
  -p tasks/fir_events -a tasks.fir_events.agents:ContinuousCodex -m "${MODEL:?}" \
  -k 5 -n 4 --job-name "${JOB_NAME:?}"
```

使用标准 `codex` 或 `claude-code` 时，Harbor 会在 Agent 主动退出时结束该阶段。续跑适配器让正常返回的试验继续工作，底层 Agent 或模型调用错误会按 Harbor 的错误流程处理。

Harbor 默认写入 `jobs/<批次名>/`。每次试验的 `result.json` 保存状态和奖励，`verifier/metrics.json` 保存验证样本数、基线与候选指令数及加速比。独立版在 Web UI 中使用 `embeddedgym/fir-events-linux`。

## 查看评测

需要 Python 3.11+，无需安装 Python 依赖。

```sh
python3 -m webui.server --jobs-dir jobs
```

打开 <http://127.0.0.1:8000>。运行记录可按任务、Agent、模型和批次浏览，并查看阶段耗时、搜索 Agent 轨迹、核对验收结果和提交差异。可在左侧目录删除已结束的试验，记录会移至结果目录下的 `.trash/trial-*/<批次>/<试验>`，可将试验目录移回原批次恢复。任务清单从本地任务目录读取配置和题面。运行记录和模型排行在页面可见时每秒刷新，展示 Harbor 已写入磁盘的最新进展。模型排行按同一任务的平均有效奖励排序，Oracle 和 NOP 校准记录在运行记录页查看。`--jobs-dir` 可以指向从其他评测机器复制回来的结果目录。

## 添加 Harbor 任务

在 `tasks/<id>/` 创建 `task.toml`、`instruction.md`、`environment/Dockerfile`、`tests/test.sh` 和 `solution/solve.sh`。每个任务自带运行依赖。使用独立裁判时，在 `task.toml` 声明需要传入的提交文件。可复用任务镜像的干净实例与独立的 `tests/`，也可通过 `tests/Dockerfile` 打包专用裁判环境。裁判将奖励写入 Harbor 规定的 `/logs/verifier/reward.txt` 或 `reward.json`。任务加入目录后即可随 `harbor run -p tasks` 评测，通用试验结果和日志会在 Web UI 中显示。[Harbor 任务配置](https://github.com/harbor-framework/harbor/blob/main/docs-mintlify/tasks/configuration.mdx) · [独立裁判](https://github.com/harbor-framework/harbor/blob/main/docs-mintlify/tasks/separate-verifier.mdx)

## 社区与致谢

各任务的灵感来源、参考规范和署名见[任务目录](tasks/README.md)与[发布目录](release/COMMUNITY.md)。

## 许可证

本项目采用 [MIT 许可证](LICENSE)。
