"""Generate a messy raw sales extract (synthetic) for the dashboard project."""
import numpy as np, pandas as pd
rng = np.random.default_rng(7)
products = {"Laptop Pro 15": ("Electronics", 1200), "Wireless Mouse": ("Accessories", 25),
            "Mechanical Keyboard": ("Accessories", 90), "4K Monitor": ("Electronics", 420),
            "USB-C Hub": ("Accessories", 45), "Noise-Cancelling Headphones": ("Audio", 230),
            "Bluetooth Speaker": ("Audio", 80), "Webcam HD": ("Accessories", 60),
            "Tablet 10in": ("Electronics", 350), "Smartwatch": ("Wearables", 199),
            "Fitness Band": ("Wearables", 59), "External SSD 1TB": ("Storage", 110)}
n = 20000
names = rng.choice(list(products), n, p=np.array([.07,.14,.08,.07,.12,.06,.09,.08,.06,.07,.08,.08]))
dates = pd.to_datetime("2023-01-01") + pd.to_timedelta(rng.integers(0, 730, n), unit="D")
season = 1 + 0.35 * (dates.month.isin([11, 12])) + 0.1 * (dates.year == 2024)
df = pd.DataFrame({"order_id": np.arange(1, n + 1), "order_date": dates, "product": names,
                   "region": rng.choice(["North", "South", "East", "West"], n, p=[.28,.22,.27,.23]),
                   "quantity": rng.integers(1, 5, n)})
df["unit_price"] = [products[p][1] * rng.uniform(.9, 1.05) for p in df["product"]]
df["unit_price"] = df.unit_price.round(2)
df["category"] = df["product"].map(lambda p: products[p][0])
keep = rng.random(n) < (season / season.max())            # seasonality / growth
df = df[keep].reset_index(drop=True)
# mess: inconsistent text, missing values, duplicates, string dates
df.loc[df.sample(frac=.05, random_state=1).index, "region"] = df.region.str.lower()
df.loc[df.sample(frac=.03, random_state=2).index, "product"] += "  "
df.loc[df.sample(frac=.02, random_state=3).index, "quantity"] = np.nan
df.loc[df.sample(frac=.02, random_state=4).index, "region"] = np.nan
df["order_date"] = df.order_date.dt.strftime("%Y-%m-%d")
df = pd.concat([df, df.sample(150, random_state=5)])
df.to_csv("data/sales_raw.csv", index=False); print("Raw rows:", len(df))
