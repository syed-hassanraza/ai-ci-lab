from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent


def main():
    runs = pd.read_csv(ROOT / "test_runs.csv").sort_values(["test", "run"])
    runs["failed"] = (runs["result"] == "fail").astype(int)
    flip_rates = (
        runs.groupby("test")["failed"]
        .apply(lambda results: results.diff().abs().sum() / (len(results) - 1))
        .sort_values(ascending=False)
    )

    print("Test flip rates (highest first):")
    for test, rate in flip_rates.items():
        print(f"{test}: {rate:.3f}")

    quarantined = flip_rates[flip_rates >= 0.20].index.tolist()
    (Path.cwd() / "quarantine.txt").write_text(
        "".join(f"{test}\n" for test in quarantined), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
