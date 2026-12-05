# Build Failure Model Comparison

| Model | Feature set | Precision | Recall | False alarm rate |
| --- | --- | ---: | ---: | ---: |
| Logistic Regression | Baseline (3 features) | 0.588 | 0.469 | 0.244 |
| Logistic Regression | With 2 added features (5 features) | 0.552 | 0.500 | 0.302 |
| Random Forest | Baseline (3 features) | 0.580 | 0.453 | 0.244 |
| Random Forest | With 2 added features (5 features) | 0.554 | 0.484 | 0.291 |

The Logistic Regression five-feature model was saved because it had the higher five-feature F1 score on the stratified test split.
