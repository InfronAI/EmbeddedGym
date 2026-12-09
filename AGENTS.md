# EmbeddedGym Conventions

- Evaluation tasks live in `tasks/<id>/`. Each Harbor task declares its own container environment, submitted artifacts, verifier, and Oracle, and can run without the Web UI.
- After changing a verifier or scoring rule, validate positive and negative samples with Harbor's Oracle and NOP. Never place reference solutions or hidden inputs in the Agent image.
- The Web UI reads evaluation artifacts from Harbor's `jobs/` directory. Generic results for new tasks should render directly; task-specific metrics are emitted by the verifier.
- The current Codex session performs analysis, implementation, and verification directly. Unless the user authorizes running actual model evaluations, use only the model-free Oracle, NOP, and local tests.
