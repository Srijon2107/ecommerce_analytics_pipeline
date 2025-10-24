import pandas as pd

df = pd.read_csv("../data/processed/products.csv")

print("\n🧾 Columns detected by pandas:\n", df.columns.tolist())
print("\n🧾 Data types:\n", df.dtypes)
print("\n🧾 Last few rows (to spot extra blanks):")
print(df.tail(5))
