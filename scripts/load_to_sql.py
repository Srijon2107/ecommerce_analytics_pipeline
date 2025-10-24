import pandas as pd
import mysql.connector
from mysql.connector import Error

# ------------------ MySQL Connection Info ------------------
DB_HOST = "localhost"
DB_USER = "ecom_user"
DB_PASSWORD = "Srijon@1234"  # <-- replace with your password
DB_NAME = "ecommerce_analytics"

# ------------------ Table Columns ------------------
TABLE_COLUMNS = {
    "customers": [
        "customer_id", "customer_unique_id", "customer_zip_code_prefix",
        "customer_city", "customer_state"
    ],
    "products": [
        "product_id", "product_category_name_english", "product_weight_g",
        "product_length_cm", "product_height_cm", "product_width_cm",
        "product_photos_qty"
    ],
    "sellers": [
        "seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"
    ],
    "orders": [
        "order_id", "customer_id", "order_status", "order_purchase_timestamp",
        "order_approved_at", "order_delivered_carrier_date",
        "order_delivered_customer_date", "order_estimated_delivery_date"
    ],
    "order_items": [
        "order_id", "order_item_id", "product_id", "seller_id",
        "shipping_limit_date", "price", "freight_value"
    ],
    "order_payments": [
        "order_id", "payment_sequential", "payment_type", "payment_installments",
        "payment_value"
    ],
    "order_reviews": [
        "review_id", "order_id", "review_score", "review_comment_title",
        "review_comment_message", "review_creation_date", "review_answer_timestamp"
    ]
}

# ------------------ Datetime Columns ------------------
DATETIME_COLUMNS = {
    "orders": [
        "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date", "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
}

# ------------------ Load CSV to MySQL ------------------
def load_csv_to_sql(conn, csv_file, table_name):
    try:
        print(f"\n📦 Loading {table_name}...")

        # Read CSV
        df = pd.read_csv(csv_file, dtype=str).replace("nan", None)  # read all as string, fix 'nan'
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]        # drop unnamed cols
        df = df.loc[:, ~df.columns.isna()]                          # drop NaN column headers

        # Keep only MySQL columns
        df = df[[col for col in df.columns if col in TABLE_COLUMNS[table_name]]]

        # Handle datetime columns
        if table_name in DATETIME_COLUMNS:
            for col in DATETIME_COLUMNS[table_name]:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)

        # Drop duplicates on primary key
        if table_name in ["order_reviews", "customers", "products", "sellers", "orders"]:
            pk = TABLE_COLUMNS[table_name][0]
            df = df.drop_duplicates(subset=pk)

        # Convert all empty strings / NaNs → None (for SQL NULL)
        df = df.replace({pd.NA: None, "": None, "nan": None, "NaN": None})
        df = df.where(pd.notnull(df), None)

        # Build insert query
        cursor = conn.cursor()
        cols = ", ".join(df.columns)
        placeholders = ", ".join(["%s"] * len(df.columns))
        sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"

        # Execute batch insert
        cursor.executemany(sql, df.values.tolist())
        conn.commit()
        print(f"✅ Successfully loaded {len(df)} rows into {table_name}")

    except Error as e:
        print(f"❌ Failed to insert data into {table_name}: {e}")
    except Exception as e:
        print(f"⚠️ Unexpected error in {table_name}: {e}")

# ------------------ Main Script ------------------
def main():
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        print("✅ Connected to MySQL database")

        # Disable foreign key checks temporarily
        cursor = conn.cursor()
        cursor.execute("SET FOREIGN_KEY_CHECKS=0;")

        # Load data in parent → child order
        TABLE_ORDER = [
            "customers", "products", "sellers", "orders",
            "order_items", "order_payments", "order_reviews"
        ]

        for table_name in TABLE_ORDER:
            csv_file = f"../data/processed/{table_name}.csv"
            load_csv_to_sql(conn, csv_file, table_name)

        # Re-enable foreign key checks
        cursor.execute("SET FOREIGN_KEY_CHECKS=1;")

        conn.close()
        print("\n🎉 All CSVs have been loaded into MySQL!")

    except Error as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    main()
