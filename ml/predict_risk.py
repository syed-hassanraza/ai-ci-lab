import os
import subprocess
import sys
from pathlib import Path

import joblib
import pandas as pd


ROOT = Path(__file__).resolve().parent
FEATURES = [
    "files_changed",
    "lines_changed",
    "deps_updated",
    "test_duration_trend",
    "author_recent_commits",
]


def git_output(*args):
    result = subprocess.run(
        ["git", *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def collect_features(base_branch):
    numstat = git_output("diff", "--numstat", f"{base_branch}...HEAD")
    files_changed = 0
    lines_changed = 0
    deps_updated = 0
    for line in numstat.splitlines():
        added, deleted, filename = line.split("\t", 2)
        files_changed += 1
        if added.isdigit() and deleted.isdigit():
            added_lines = int(added)
            lines_changed += added_lines + int(deleted)
            if filename == "requirements.txt":
                deps_updated += added_lines

    try:
        recent_commits = int(git_output("rev-list", "--count", "--since=7 days ago", "HEAD"))
        if git_output("rev-parse", "--is-shallow-repository") == "true":
            recent_commits = 5
    except (subprocess.CalledProcessError, ValueError):
        recent_commits = 5

    return pd.DataFrame(
        [[files_changed, lines_changed, deps_updated, 0.05, recent_commits]],
        columns=FEATURES,
    )


def main():
    base_branch = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    features = collect_features(base_branch)
    model = joblib.load(ROOT / "model.joblib")
    probability = float(model.predict_proba(features)[0][1])
    level = "LOW" if probability < 0.30 else "MEDIUM" if probability < 0.60 else "HIGH"

    values = features.iloc[0]
    if hasattr(model, "feature_importances_"):
        contributions = model.feature_importances_
    else:
        contributions = model.coef_[0] * values.to_numpy()
    top_indexes = sorted(
        range(len(FEATURES)),
        key=lambda index: abs(contributions[index]),
        reverse=True,
    )[:2]
    reasons = [
        f"- `{FEATURES[index]}` (contribution: {contributions[index]:.3f})"
        for index in top_indexes
    ]

    print(f"Build risk: {level} ({probability:.3f})")
    print("Top contributing features:")
    print("\n".join(reasons))
    report = "\n".join(
        [
            "<!-- risk-report -->",
            "# Build Risk Report",
            "",
            f"- **Risk level:** {level}",
            f"- **Failure probability:** {probability:.3f}",
            "- **Top contributing features:**",
            *reasons,
            "",
        ]
    )
    (Path.cwd() / "risk_comment.md").write_text(report, encoding="utf-8")
    (Path.cwd() / "risk_level.txt").write_text(level, encoding="utf-8")
    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as output_file:
            output_file.write(f"level={level}\n")


if __name__ == "__main__":
    main()
