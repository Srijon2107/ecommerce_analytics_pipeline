import mysql.connector
from mysql.connector import Error

# MySQL credentials
DB_HOST = "localhost"
DB_USER = "ecom_user"
DB_PASSWORD = "Srijon@1234"  # <-- your updated password
DB_NAME = "ecommerce_analytics"

try:
    conn = mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME
    )
    if conn.is_connected():
        print("✅ Successfully connected to MySQL!")
        conn.close()
except Error as e:
    print(f"❌ Connection failed: {e}")
