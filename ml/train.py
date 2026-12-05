from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split


ROOT = Path(__file__).resolve().parent
BASE_FEATURES = ["files_changed", "lines_changed", "deps_updated"]
ALL_FEATURES = BASE_FEATURES + ["test_duration_trend", "author_recent_commits"]


def evaluate(model, x_train, x_test, y_train, y_test):
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    tn, fp, _, _ = confusion_matrix(y_test, predictions, labels=[0, 1]).ravel()
    return {
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions, zero_division=0),
        "false_alarm_rate": fp / (fp + tn) if fp + tn else 0.0,
        "f1": f1_score(y_test, predictions, zero_division=0),
    }


def main():
    data = pd.read_csv(ROOT / "build_history.csv")
    target = data["failed"]
    train_indexes, test_indexes = train_test_split(
        data.index, test_size=0.25, random_state=42, stratify=target
    )
    models = {
        "Logistic Regression": lambda: LogisticRegression(max_iter=5000),
        "Random Forest": lambda: RandomForestClassifier(random_state=42),
    }
    results = {}
    trained_models = {}

    for model_name, model_factory in models.items():
        results[model_name] = {}
        for feature_set, features in (
            ("Baseline (3 features)", BASE_FEATURES),
            ("With 2 added features (5 features)", ALL_FEATURES),
        ):
            candidate = model_factory()
            metrics = evaluate(
                candidate,
                data.loc[train_indexes, features],
                data.loc[test_indexes, features],
                target.loc[train_indexes],
                target.loc[test_indexes],
            )
            results[model_name][feature_set] = metrics
            if feature_set == "With 2 added features (5 features)":
                trained_models[model_name] = candidate

    saved_model_name = max(
        trained_models,
        key=lambda name: results[name]["With 2 added features (5 features)"]["f1"],
    )
    joblib.dump(trained_models[saved_model_name], ROOT / "model.joblib")

    lines = [
        "# Build Failure Model Comparison",
        "",
        "| Model | Feature set | Precision | Recall | False alarm rate |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for model_name in models:
        for feature_set in (
            "Baseline (3 features)",
            "With 2 added features (5 features)",
        ):
            metrics = results[model_name][feature_set]
            lines.append(
                f"| {model_name} | {feature_set} | {metrics['precision']:.3f} | "
                f"{metrics['recall']:.3f} | {metrics['false_alarm_rate']:.3f} |"
            )
    lines.extend(
        [
            "",
            f"The {saved_model_name} five-feature model was saved because it had the higher "
            "five-feature F1 score on the stratified test split.",
        ]
    )
    (ROOT / "metrics.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
