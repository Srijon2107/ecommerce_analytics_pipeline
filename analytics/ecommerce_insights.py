import os
import pandas as pd
import mysql.connector
from mysql.connector import Error

# ------------------ Database Config ------------------

DB_CONFIG = {
    "host": "localhost",
    "user": "ecom_user",
    "password": "Srijon@1234",
    "database": "ecommerce_analytics"
}

# ------------------ Ensure results directory ------------------

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

# ------------------ SQL Queries (20 Business Insights) ------------------

BUSINESS_QUERIES = {
    # 1. Monthly Revenue Trend
    "monthly_revenue": """
        SELECT DATE_FORMAT(order_purchase_timestamp, '%Y-%m') AS month,
               ROUND(SUM(oi.price + oi.freight_value), 2) AS total_revenue
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY month
        ORDER BY month;
    """,

    # 2. Top 10 Best-Selling Product Categories
    "top_categories": """
        SELECT p.product_category_name_english AS category,
               COUNT(oi.product_id) AS total_sold
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        GROUP BY category
        ORDER BY total_sold DESC
        LIMIT 10;
    """,

    # 3. Top 10 Sellers by Revenue
    "top_sellers": """
        SELECT s.seller_id,
               ROUND(SUM(oi.price + oi.freight_value), 2) AS total_sales
        FROM order_items oi
        JOIN sellers s ON oi.seller_id = s.seller_id
        GROUP BY s.seller_id
        ORDER BY total_sales DESC
        LIMIT 10;
    """,

    # 4. Payment Method Distribution
    "payment_distribution": """
        SELECT payment_type,
               COUNT(*) AS num_payments,
               ROUND(SUM(payment_value), 2) AS total_value
        FROM order_payments
        GROUP BY payment_type
        ORDER BY total_value DESC;
    """,

    # 5. Average Delivery Time by State
    "avg_delivery_time": """
        SELECT c.customer_state,
               ROUND(AVG(DATEDIFF(o.order_delivered_customer_date, o.order_purchase_timestamp)), 2) AS avg_days
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.order_status = 'delivered'
        GROUP BY c.customer_state
        ORDER BY avg_days ASC;
    """,

    # 6. Orders by Status
"order_status_counts": """
    SELECT order_status, COUNT(*) AS total_orders
    FROM orders
    GROUP BY order_status;
""",

# 7. Customer Loyalty – Repeat Buyers
"repeat_customers": """
    SELECT COUNT(*) AS repeat_buyers
    FROM (
        SELECT customer_unique_id
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        GROUP BY customer_unique_id
        HAVING COUNT(o.order_id) > 1
    ) AS repeated;
""",

# 8. Top 10 Cities by Number of Orders
"top_cities_orders": """
    SELECT c.customer_city,
           COUNT(o.order_id) AS num_orders
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY c.customer_city
    ORDER BY num_orders DESC
    LIMIT 10;
""",

# 9. Revenue Contribution by State
"revenue_by_state": """
    SELECT c.customer_state,
           ROUND(SUM(oi.price + oi.freight_value), 2) AS revenue
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_state
    ORDER BY revenue DESC;
""",

# 10. Average Order Value (AOV)
"average_order_value": """
    SELECT ROUND(SUM(oi.price + oi.freight_value) / COUNT(DISTINCT o.order_id), 2) AS avg_order_value
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered';
""",

# 11. Total Number of Customers per State
"customers_per_state": """
    SELECT customer_state, COUNT(DISTINCT customer_id) AS num_customers
    FROM customers
    GROUP BY customer_state
    ORDER BY num_customers DESC;
""",

# 12. Total Freight Value per Seller
"freight_by_seller": """
    SELECT s.seller_id, ROUND(SUM(oi.freight_value), 2) AS total_freight
    FROM order_items oi
    JOIN sellers s ON oi.seller_id = s.seller_id
    GROUP BY s.seller_id
    ORDER BY total_freight DESC
    LIMIT 10;
""",

# 13. Most Used Payment Installment Count
"common_installments": """
    SELECT payment_installments, COUNT(*) AS usage_count
    FROM order_payments
    GROUP BY payment_installments
    ORDER BY usage_count DESC
    LIMIT 10;
""",

# 14. Category-wise Average Review Score
"category_review_scores": """
    SELECT p.product_category_name_english AS category,
           ROUND(AVG(r.review_score), 2) AS avg_score
    FROM order_reviews r
    JOIN orders o ON r.order_id = o.order_id
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY category
    ORDER BY avg_score DESC
    LIMIT 10;
""",

# 15. Orders by Weekday
"orders_by_weekday": """
    SELECT DAYNAME(order_purchase_timestamp) AS weekday,
           COUNT(order_id) AS total_orders
    FROM orders
    GROUP BY weekday
    ORDER BY FIELD(weekday, 'Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday');
""",

# 16. Average Shipping Cost per Order
"avg_shipping_cost": """
    SELECT ROUND(AVG(freight_value), 2) AS avg_shipping_cost
    FROM order_items;
""",

# 17. % of Delivered vs Canceled Orders
"delivery_vs_canceled": """
    SELECT order_status,
           ROUND((COUNT(*) / (SELECT COUNT(*) FROM orders)) * 100, 2) AS percentage
    FROM orders
    WHERE order_status IN ('delivered', 'canceled')
    GROUP BY order_status;
""",

# 18. Top 10 Products by Revenue
"top_products": """
    SELECT p.product_id, p.product_category_name_english,
           ROUND(SUM(oi.price + oi.freight_value), 2) AS revenue
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    GROUP BY p.product_id
    ORDER BY revenue DESC
    LIMIT 10;
""",

# 19. Monthly Customer Growth
"customer_growth": """
    SELECT DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS first_purchase_month,
       COUNT(DISTINCT c.customer_unique_id) AS new_customers
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
ORDER BY first_purchase_month;

""",

# 20. Average Review Response Delay
"review_response_time": """
    SELECT ROUND(AVG(TIMESTAMPDIFF(HOUR, review_creation_date, review_answer_timestamp)), 2) AS avg_response_hours
    FROM order_reviews;
"""

}

# ------------------ Function to Run Queries ------------------

def run_query(conn, query_name, query):
    print(f"\n📊 Running query: {query_name} ...")
    try:
        df = pd.read_sql_query(query, conn)
        file_path = os.path.join(RESULTS_DIR, f"{query_name}.csv")
        df.to_csv(file_path, index=False)
        print(f"✅ Saved {query_name}.csv with {len(df)} rows")
    except Exception as e:
        print(f"❌ Query failed ({query_name}): {e}")

# ------------------ Main ------------------

def main():
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            print("✅ Connected to MySQL database")

            for name, query in BUSINESS_QUERIES.items():
                run_query(conn, name, query)

            print("\n🎉 All queries executed successfully!")
            print(f"📂 Results saved in: {RESULTS_DIR}")
        else:
            print("❌ Database connection could not be established.")
    except Error as e:
        print(f"❌ Database connection failed: {e}")
    finally:
        if conn and conn.is_connected():
            conn.close()
            print("🔒 Database connection closed.")

# ------------------ Entry Point ------------------

if __name__ == "__main__":
    main()
