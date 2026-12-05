from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent


def main():
    rng = np.random.default_rng(42)
    n = 600
    data = pd.DataFrame(
        {
            "files_changed": rng.integers(1, 41, n),
            "lines_changed": rng.integers(5, 1501, n),
            "deps_updated": rng.integers(0, 9, n),
            "test_duration_trend": rng.uniform(-0.2, 0.5, n),
            "author_recent_commits": rng.integers(1, 31, n),
        }
    )
    noise = rng.normal(0, 0.8, n)
    score = (
        -3.2
        + 0.035 * data["files_changed"]
        + 0.0014 * data["lines_changed"]
        + 0.11 * data["deps_updated"]
        + 1.2 * data["test_duration_trend"]
        + 0.025 * data["author_recent_commits"]
        + noise
    )
    failure_probability = 1 / (1 + np.exp(-score))
    data["failed"] = rng.binomial(1, failure_probability)
    data.to_csv(ROOT / "build_history.csv", index=False)

    tests = ["test_orders", "test_inventory", "test_api", "test_database", "test_report"]
    flaky_probabilities = [0.0, 0.0, 0.35, 0.4, 0.45]
    runs = [
        {
            "test": test,
            "run": run,
            "result": "fail" if rng.random() < fail_probability else "pass",
        }
        for test, fail_probability in zip(tests, flaky_probabilities)
        for run in range(1, 21)
    ]
    pd.DataFrame(runs, columns=["test", "run", "result"]).to_csv(
        ROOT / "test_runs.csv", index=False
    )


if __name__ == "__main__":
    main()
