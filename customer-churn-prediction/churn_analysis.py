# %% [markdown]
# # Customer Churn Prediction
# Cleaning, EDA and modelling of customer churn with Pandas, Seaborn and scikit-learn.

# %%
import json, warnings
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, ConfusionMatrixDisplay, classification_report)
warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")

# %% [markdown]
# ## 1. Load data

# %%
raw = pd.read_csv("data/customer_churn_raw.csv")
print(f"Raw records: {len(raw):,}")
raw.info()

# %% [markdown]
# ## 2. Clean data: duplicates, missing values, outliers

# %%
df = raw.drop_duplicates(subset="customer_id").copy()
print("After removing duplicates:", len(df))
print("\nMissing values:\n", df.isna().sum()[df.isna().sum() > 0])

# Impute: median for numerics (robust to outliers)
for col in ["tenure_months", "monthly_charges", "total_charges"]:
    df[col] = df[col].fillna(df[col].median())

# Outliers: cap at 1.5*IQR whiskers (winsorise) rather than dropping rows
def cap_iqr(s):
    q1, q3 = s.quantile([.25, .75]); iqr = q3 - q1
    return s.clip(q1 - 1.5 * iqr, q3 + 1.5 * iqr)

n_out = ((df.monthly_charges > df.monthly_charges.quantile(.75) +
          1.5 * (df.monthly_charges.quantile(.75) - df.monthly_charges.quantile(.25)))).sum()
print(f"Outliers detected in monthly_charges: {n_out}")
for col in ["monthly_charges", "total_charges"]:
    df[col] = cap_iqr(df[col])
print("Clean records:", len(df))

# %% [markdown]
# ## 3. Exploratory data analysis

# %%
fig, ax = plt.subplots(2, 2, figsize=(13, 9))
sns.barplot(data=df, x="contract", y="churn", ax=ax[0, 0], errorbar=None)
ax[0, 0].set_title("Churn rate by contract type"); ax[0, 0].set_ylabel("Churn rate")
sns.histplot(data=df, x="tenure_months", hue="churn", multiple="stack", bins=24, ax=ax[0, 1])
ax[0, 1].set_title("Tenure distribution by churn")
sns.boxplot(data=df, x="churn", y="monthly_charges", ax=ax[1, 0])
ax[1, 0].set_title("Monthly charges vs churn (after outlier capping)")
sns.barplot(data=df, x="support_calls", y="churn", ax=ax[1, 1], errorbar=None)
ax[1, 1].set_title("Churn rate by number of support calls")
plt.tight_layout(); plt.savefig("figures/eda_overview.png", dpi=130); plt.close()

plt.figure(figsize=(7, 5))
sns.heatmap(df.select_dtypes("number").corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0)
plt.title("Correlation matrix"); plt.tight_layout()
plt.savefig("figures/correlation_heatmap.png", dpi=130); plt.close()

print(f"Overall churn rate: {df.churn.mean():.1%}")
print(df.groupby("contract").churn.mean().round(3))
print(df.groupby("payment_method").churn.mean().round(3))

# %% [markdown]
# ## 4. Modelling: Logistic Regression vs Random Forest

# %%
X = df.drop(columns=["customer_id", "churn"]); y = df.churn
num = X.select_dtypes("number").columns.tolist()
cat = X.select_dtypes("object").columns.tolist()
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=.2, stratify=y, random_state=42)

def make(model, scale):
    pre = ColumnTransformer([("num", StandardScaler() if scale else "passthrough", num),
                             ("cat", OneHotEncoder(handle_unknown="ignore"), cat)])
    return Pipeline([("pre", pre), ("model", model)])

models = {
    "Logistic Regression": make(LogisticRegression(max_iter=1000), True),
    "Random Forest": make(RandomForestClassifier(n_estimators=300, max_depth=10,
                                                 min_samples_leaf=5, random_state=42, n_jobs=-1), False),
}
results = {}
for name, pipe in models.items():
    pipe.fit(X_tr, y_tr)
    pred, proba = pipe.predict(X_te), pipe.predict_proba(X_te)[:, 1]
    results[name] = dict(
        accuracy=accuracy_score(y_te, pred), precision=precision_score(y_te, pred),
        recall=recall_score(y_te, pred), f1=f1_score(y_te, pred), roc_auc=roc_auc_score(y_te, proba),
        cv_accuracy=cross_val_score(pipe, X_tr, y_tr, cv=5, scoring="accuracy").mean())
    print(f"\n=== {name} ===\n", classification_report(y_te, pred))

res = pd.DataFrame(results).T.round(4)
print(res)

# %% [markdown]
# ## 5. Evaluation plots

# %%
fig, ax = plt.subplots(1, 2, figsize=(11, 4.5))
for a, (name, pipe) in zip(ax, models.items()):
    ConfusionMatrixDisplay.from_estimator(pipe, X_te, y_te, ax=a, cmap="Blues", colorbar=False)
    a.set_title(f"{name}\naccuracy {results[name]['accuracy']:.1%}")
plt.tight_layout(); plt.savefig("figures/confusion_matrices.png", dpi=130); plt.close()

rf = models["Random Forest"]
names = rf.named_steps["pre"].get_feature_names_out()
imp = pd.Series(rf.named_steps["model"].feature_importances_, index=names).sort_values().tail(12)
imp.index = [i.split("__")[1] for i in imp.index]
imp.plot.barh(figsize=(8, 5), title="Top 12 feature importances (Random Forest)")
plt.tight_layout(); plt.savefig("figures/feature_importance.png", dpi=130); plt.close()

best = res.accuracy.idxmax()
json.dump({"best_model": best, "metrics": res.to_dict("index"),
           "records_raw": len(raw), "records_clean": len(df)},
          open("metrics.json", "w"), indent=2)
print(f"\nBest model: {best} ({res.loc[best, 'accuracy']:.1%} accuracy)")

# %% [markdown]
# ## 6. Key findings
# * Month-to-month contracts, short tenure, electronic-check payments and frequent support calls drive churn.
# * Customers without tech support churn more.
# * Use predicted churn probability to target retention offers at high-risk customers.
