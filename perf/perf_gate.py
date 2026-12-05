import json
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
THRESHOLDS = {
    "p95_ms": ("P95_THRESHOLD", 0.10),
    "p99_ms": ("P99_THRESHOLD", 0.20),
    "peak_mem_kb": ("MEM_THRESHOLD", 0.15),
}


def main():
    with (ROOT / "baseline.json").open(encoding="utf-8") as baseline_file:
        baseline = json.load(baseline_file)
    with (ROOT / "current.json").open(encoding="utf-8") as current_file:
        current = json.load(current_file)

    failures = []
    for metric, (environment_name, default_threshold) in THRESHOLDS.items():
        threshold = float(os.environ.get(environment_name, default_threshold))
        allowed = baseline[metric] * (1 + threshold)
        if current[metric] > allowed:
            failures.append(
                f"{metric} exceeded threshold: baseline={baseline[metric]:.3f}, "
                f"current={current[metric]:.3f}, allowed={allowed:.3f}"
            )

    if failures:
        print("Performance gate failed:")
        print("\n".join(failures))
        sys.exit(1)
    print("Performance OK")


if __name__ == "__main__":
    main()
