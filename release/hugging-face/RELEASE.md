# Upload and run EmbeddedGym

From this directory, sign in to Hugging Face, set `HF_DATASET_ID` to the target `organization/embeddedgym` repository, and run the command below. The dataset is released under the MIT License; its text is included as `LICENSE` and the Dataset Card records `license: mit`. The initial upload command creates a private repository if the destination does not exist. Check the current visibility when uploading to an existing repository. [Hugging Face CLI upload](https://huggingface.co/docs/huggingface_hub/en/guides/cli)

```sh
hf auth login
hf upload "$HF_DATASET_ID" . . --repo-type dataset --private
```

## FIR continuation adapter

From this directory, the included Harbor 0.28.0 adapter resumes the same Codex session after a clean return. Harbor governs the 60-minute agent timeout. Set `MODEL` and configure the agent's credentials before running. The adapter also provides `ContinuousClaudeCode`.

```sh
PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}" harbor run \
  -p tasks/fir_events -a tasks.fir_events.agents:ContinuousCodex \
  -m "${MODEL:?}" --job-name fir-optimization
```
