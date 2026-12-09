# EmbeddedGym Release Preparation

This release bundles all 20 standalone Harbor tasks. The English READMEs in both release directories target evaluation users and list task contents, time budgets, scoring conditions, measured calibration results, and community sources.

| Release directory | Contents | Usage |
| --- | --- | --- |
| [Harbor Hub](harbor-hub/README.md) | `dataset.toml`, 20 task packages, release notes, and calibration summary | Publish a dataset with a pinned content hash using `harbor publish`. |
| [Hugging Face](hugging-face/README.md) | Dataset Card, a 20-line JSONL index, `tasks/`, the FIR continuation adapter, and calibration summary | Upload the whole directory with `hf upload`. The index can be browsed in the Dataset Viewer, and the tasks can be run directly by Harbor. |

## Pre-release Checklist

- The Harbor Hub target is `infronai/embeddedgym-bench` and the Hugging Face target is `InfronAI/EmbeddedGym-Bench`; both are private. When switching Harbor organizations, regenerate with the command below.
- Both release directories include the root MIT `LICENSE`; the Harbor manifest records it as a dataset file, and the Hugging Face Dataset Card sets `license` to `mit`. Update both places when changing the license.
- Both directories include the Oracle and verifier data needed for reproduction. The public directories expose this material; for blind evaluation, prepare separate undisclosed cases. The release directories copy only the selected task source files and summary evidence from the repository.

## Regeneration

Run from the repository root with a Harbor organization that has publish rights. The command refreshes local release files, preserving both READMEs and the existing license. When features, scoring, or the task list change, rerun the Oracle and NOP and update the calibration summary and dataset version accordingly.

```sh
uv run --python 3.13 --with 'harbor==0.28.0' python release/prepare.py --harbor-org "$HARBOR_ORG"
```

Release endpoints are [Harbor Hub](https://hub.harborframework.com/datasets/infronai/embeddedgym-bench) and [Hugging Face](https://huggingface.co/datasets/InfronAI/EmbeddedGym-Bench).
