"""Verify the collected sources in a fresh, offline copy of the task image."""

import json
import sys
from pathlib import Path

sys.path.insert(0, "/opt/fir-bench")

from benchmark import evaluate

logs = Path("/logs/verifier")
report = evaluate(Path("/app"), seed=0x192DBAC57)
(logs / "metrics.json").write_text(json.dumps(report, indent=2) + "\n")
(logs / "reward.txt").write_text(f"{report['reward']}\n")
print(json.dumps(report, indent=2))
