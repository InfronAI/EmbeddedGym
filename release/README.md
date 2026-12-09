# EmbeddedGym 发布准备

本次发布包含全部 20 个独立 Harbor 任务。两个发布目录的英文 README 面向评测使用者，列出任务内容、时间预算、评分条件、实测校准结果和社区来源。

| 发布目录 | 内容 | 使用方式 |
| --- | --- | --- |
| [Harbor Hub](harbor-hub/README.md) | `dataset.toml`、20 个任务包、发布说明和校准摘要 | 使用 `harbor publish` 发布固定内容哈希的数据集。 |
| [Hugging Face](hugging-face/README.md) | Dataset Card、20 行 JSONL 索引、`tasks/`、FIR 续跑适配器和校准摘要 | 使用 `hf upload` 上传整个目录。索引可在 Dataset Viewer 浏览，任务可由 Harbor 直接运行。 |

## 发布前确认

- Harbor Hub 的发布目标为 `infronai/embeddedgym-bench`，Hugging Face 的发布目标为 `InfronAI/EmbeddedGym-Bench`。两者均为私有。更换 Harbor 组织时，按下方命令重新生成。
- 两个发布目录均包含根目录的 MIT `LICENSE`，Harbor 清单将其记录为数据集文件，Hugging Face Dataset Card 的 `license` 字段为 `mit`。更换许可证时需同步更新这两处。
- 两个目录都包含复现所需的 Oracle 和裁判数据。公开目录会公开这些材料；需要盲评时，应另备未公开的用例。发布目录只从仓库复制指定任务源文件和汇总证据。

## 重新生成

在仓库根目录运行，使用有权发布的 Harbor 组织名。命令更新本地发布文件，保留两个 README 和已有的许可证。功能、评分或任务清单变更时，重新运行 Oracle 和 NOP，并同步更新校准摘要和数据集版本。

```sh
uv run --python 3.13 --with 'harbor==0.28.0' python release/prepare.py --harbor-org "$HARBOR_ORG"
```

发布入口为 [Harbor Hub](https://hub.harborframework.com/datasets/infronai/embeddedgym-bench) 和 [Hugging Face](https://huggingface.co/datasets/InfronAI/EmbeddedGym-Bench)。
