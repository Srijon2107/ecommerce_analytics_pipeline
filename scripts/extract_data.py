# scripts/extract_data.py

import os
import pandas as pd

# === 1. Define folder paths ===
RAW_PATH = "../data/raw/"
PROCESSED_PATH = "../data/processed/"

# === 2. Function to load all datasets ===
def load_csv(filename):
    """Loads a CSV and prints shape info."""
    path = os.path.join(RAW_PATH, filename)
    df = pd.read_csv(path)
    print(f"{filename}: {df.shape[0]} rows, {df.shape[1]} columns")
    return df

def main():
    print("🔹 Loading all raw datasets...")

    # Load datasets
    orders = load_csv("olist_orders_dataset.csv")
    customers = load_csv("olist_customers_dataset.csv")
    order_items = load_csv("olist_order_items_dataset.csv")
    payments = load_csv("olist_order_payments_dataset.csv")
    products = load_csv("olist_products_dataset.csv")
    sellers = load_csv("olist_sellers_dataset.csv")
    reviews = load_csv("olist_order_reviews_dataset.csv")
    category_trans = load_csv("product_category_name_translation.csv")

    # === 3. Merge product category translations ===
    products = products.merge(category_trans, on="product_category_name", how="left")

    # === 4. Save processed versions ===
    print("\n🔹 Saving processed files...")
    os.makedirs(PROCESSED_PATH, exist_ok=True)

    files_to_save = {
        "orders.csv": orders,
        "customers.csv": customers,
        "order_items.csv": order_items,
        "payments.csv": payments,
        "products.csv": products,
        "sellers.csv": sellers,
        "reviews.csv": reviews,
    }

    for filename, df in files_to_save.items():
        df.to_csv(os.path.join(PROCESSED_PATH, filename), index=False)
        print(f"✅ Saved {filename} ({df.shape[0]} rows)")

    print("\n🎉 Data extraction complete! All processed files saved in /data/processed/")

if __name__ == "__main__":
    main()
