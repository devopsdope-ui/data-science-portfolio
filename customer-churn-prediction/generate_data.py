"""Generate a realistic, messy telecom-style customer dataset (synthetic)."""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
n = 5000
df = pd.DataFrame({
    "customer_id": [f"C{100000+i}" for i in range(n)],
    "tenure_months": rng.integers(1, 73, n).astype(float),
    "contract": rng.choice(["Month-to-month", "One year", "Two year"], n, p=[.55, .25, .20]),
    "internet_service": rng.choice(["Fiber", "DSL", "None"], n, p=[.45, .38, .17]),
    "tech_support": rng.choice(["Yes", "No"], n, p=[.35, .65]),
    "payment_method": rng.choice(["Electronic check", "Credit card", "Bank transfer", "Mailed check"], n),
    "senior_citizen": rng.choice([0, 1], n, p=[.84, .16]),
    "support_calls": rng.poisson(1.5, n),
})
base = df.internet_service.map({"Fiber": 80, "DSL": 55, "None": 25})
df["monthly_charges"] = (base + rng.normal(0, 8, n)).round(2)
df["total_charges"] = (df.monthly_charges * df.tenure_months * rng.uniform(.95, 1.05, n)).round(2)

z = (-0.6 + 1.4 * (df.contract == "Month-to-month") - 1.2 * (df.contract == "Two year")
     - 0.035 * df.tenure_months + 0.012 * (df.monthly_charges - 60)
     + 0.35 * df.support_calls + 0.6 * (df.payment_method == "Electronic check")
     - 0.5 * (df.tech_support == "Yes") + 0.3 * df.senior_citizen)
df["churn"] = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)

# --- inject real-world mess ---
for col, frac in [("total_charges", .04), ("tenure_months", .02), ("monthly_charges", .02)]:
    df.loc[df.sample(frac=frac, random_state=1).index, col] = np.nan
out = df.sample(frac=.01, random_state=2).index
df.loc[out, "monthly_charges"] = df.loc[out, "monthly_charges"] * 10   # data-entry outliers
df = pd.concat([df, df.sample(40, random_state=3)])                    # duplicate rows
df.to_csv("data/customer_churn_raw.csv", index=False)
print("Raw records:", len(df))
