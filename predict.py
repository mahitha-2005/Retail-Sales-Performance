"""Stage 4: independent synthetic regression experiment (not dashboard data)."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
SEED = 42
FEATURES = ["ad_spend_inr", "store_visits", "discount_pct"]
TARGET = "daily_revenue_inr"


def main():
    rng = np.random.default_rng(SEED)
    n = 120
    data = pd.DataFrame({
        "ad_spend_inr": rng.integers(100, 1001, n),
        "store_visits": rng.integers(20, 121, n),
        "discount_pct": rng.integers(0, 21, n),
    })
    # Fictional relationship, with independent random noise.
    data[TARGET] = (500 + 2.5 * data.ad_spend_inr + 55 * data.store_visits
                    + 25 * data.discount_pct + rng.normal(0, 400, n)).round(2)
    data.index.name = "synthetic_day_id"
    data.to_csv(OUT / "05_regression_data.csv")
    X = data[FEATURES]
    y = data[TARGET]
    assert TARGET not in X.columns
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=SEED)
    assert set(X_train.index).isdisjoint(X_test.index)
    model = LinearRegression().fit(X_train, y_train)
    prediction = model.predict(X_test)
    baseline = np.full(len(y_test), y_train.mean())
    model_mae = mean_absolute_error(y_test, prediction)
    baseline_mae = mean_absolute_error(y_test, baseline)
    pd.DataFrame({"observed_synthetic_target_inr": y_test,
                  "model_estimate_inr": prediction,
                  "training_mean_baseline_inr": baseline}).to_csv(OUT / "06_test_predictions.csv")
    pd.DataFrame({"synthetic_day_id": data.index,
                  "split": ["train" if i in X_train.index else "test" for i in data.index]}).to_csv(
        OUT / "06_split_membership.csv", index=False)
    message = (
        f"Independent synthetic regression (seed {SEED})\n"
        f"Rows: {n}; training: {len(X_train)} (80%); test: {len(X_test)} (20%)\n"
        f"Features: {', '.join(FEATURES)}\nTarget: {TARGET}\n"
        f"Linear regression test MAE: INR {model_mae:,.2f}\n"
        f"Training-mean baseline test MAE: INR {baseline_mae:,.2f}\n"
        f"MAE reduction: {(1-model_mae/baseline_mae)*100:.2f}%\n"
        "Both evaluated on the same held-out test set; lower MAE is better.\n"
        "Fictional demonstration only; no causal claim or real-world forecast accuracy.\n"
    )
    (OUT / "07_regression_results.txt").write_text(message, encoding="utf-8")
    print(message, end="")


if __name__ == "__main__":
    main()
