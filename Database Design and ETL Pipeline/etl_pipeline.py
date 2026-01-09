import os
print(os.getcwd())
import pandas as pd
import mysql.connector
from mysql.connector import Error
from datetime import datetime

# -----------------------------
# Set working directory to script's folder
# -----------------------------
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
print(f"Working directory set to: {os.getcwd()}")  # Confirm current directory

# -----------------------------
# Step 1: Extract
# -----------------------------
def load_csv(file_name):
    df = pd.read_csv(file_name)
    # Normalize column names: lowercase, strip, replace spaces with underscores
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df

customers = load_csv("customers_raw.csv")
products = load_csv("products_raw.csv")
sales = load_csv("sales_raw.csv")

# Initialize report
report = []

# -----------------------------
# Step 2: Transform
# -----------------------------

# --- Customers ---
if 'customer_id' not in customers.columns:
    raise KeyError("Expected column 'customer_id' not found in customers CSV")

initial_count = len(customers)
customers.drop_duplicates(subset=['customer_id'], inplace=True)
report.append(f"Customers: Removed {initial_count - len(customers)} duplicates")

# Fill missing emails
missing_emails = customers['email'].isna().sum()
def fix_email(email, customer_id):
    # If email is missing or blank, create a unique placeholder
    if pd.isna(email) or str(email).strip() == "":
        return f"unknown_{customer_id}@example.com"
    return email
customers['email'] = customers.apply(
    lambda row: fix_email(row['email'], row['customer_id']),
    axis=1
)

# Standardize phone numbers
def standardize_phone(phone):
    if pd.isna(phone):
        return None
    phone = str(phone).replace(" ", "").replace("-", "")
    phone = "+91-" + phone[-10:]
    return phone

if 'phone' in customers.columns:
    customers['phone'] = customers['phone'].apply(standardize_phone)

# Convert registration_date to YYYY-MM-DD
def convert_date(date_str):
    try:
        return pd.to_datetime(date_str, format="%d-%m-%Y", errors="coerce").strftime("%Y-%m-%d")
    except:
        return None

if 'registration_date' in customers.columns:
    customers['registration_date'] = customers['registration_date'].apply(convert_date)

report.append(f"Customers: Filled {missing_emails} missing emails")

# --- Products ---
initial_count = len(products)
products.drop_duplicates(subset=['product_id'], inplace=True)
report.append(f"Products: Removed {initial_count - len(products)} duplicates")

if 'category' in products.columns:
    products['category'] = products['category'].str.title()

# Fill missing prices with average price of category
products['price'] = pd.to_numeric(products['price'], errors='coerce')
products['price'] = products.groupby('category')['price'].transform(lambda x: x.fillna(x.mean()))

# Fill missing stock with 0
products['stock_quantity'] = products['stock_quantity'].fillna(0)

missing_prices = products['price'].isna().sum()
report.append(f"Products: Filled {missing_prices} missing prices")

# --- Sales ---
initial_count = len(sales)
sales.drop_duplicates(subset=['transaction_id'], inplace=True)
report.append(f"Sales: Removed {initial_count - len(sales)} duplicates")

# Drop rows with missing customer_id or product_id
sales.dropna(subset=['customer_id', 'product_id'], inplace=True)

# Convert transaction_date to YYYY-MM-DD
if 'transaction_date' in sales.columns:
    sales['transaction_date'] = sales['transaction_date'].apply(convert_date)

# Calculate subtotal
sales['quantity'] = sales['quantity'].astype(int)
sales['unit_price'] = sales['unit_price'].astype(float)
sales['subtotal'] = sales['quantity'] * sales['unit_price']

# -----------------------------
# Step 3: Load into MySQL
# -----------------------------
try:
    conn = mysql.connector.connect(
        host='localhost',
        database='fleximart',
        user='root',        # replace with your MySQL username
        password='YB@1234'  # replace with your MySQL password
    )

    cursor = conn.cursor()

    # Insert customers
    for _, row in customers.iterrows():
        cursor.execute("""
            INSERT INTO customers (first_name, last_name, email, phone, city, registration_date)
            VALUES (%s, %s, %s, %s, %s, %s)
            """, (row.get('first_name'), row.get('last_name'), row.get('email'),
                  row.get('phone'), row.get('city'), row.get('registration_date'))
        )

    # Insert products
    for _, row in products.iterrows():
        cursor.execute("""
            INSERT INTO products (product_name, category, price, stock_quantity)
            VALUES (%s, %s, %s, %s)
            """, (row.get('product_name'), row.get('category'), row.get('price'), int(row.get('stock_quantity', 0)))
        )

    # Insert orders and order_items
    for _, row in sales.iterrows():
        cursor.execute("""
            INSERT INTO orders (customer_id, order_date, total_amount, status)
            VALUES (%s, %s, %s, %s)
            """, (int(str(row['customer_id']).lstrip('C')), row['transaction_date'], row['subtotal'], row.get('status', 'Pending'))
        )
        order_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal)
            VALUES (%s, %s, %s, %s, %s)
            """, (order_id, int(str(row['product_id']).lstrip('P')), row['quantity'], row['unit_price'], row['subtotal'])
        )

    conn.commit()
    report.append(f"Customers loaded: {len(customers)}")
    report.append(f"Products loaded: {len(products)}")
    report.append(f"Orders loaded: {len(sales)}")

except Error as e:
    print("Error while connecting to MySQL", e)
finally:
    if conn.is_connected():
        cursor.close()
        conn.close()

# -----------------------------
# Step 4: Save data quality report
# -----------------------------
with open("data_quality_report.txt", "w") as f:
    for line in report:
        f.write(line + "\n")

print("ETL completed successfully. Report saved as data_quality_report.txt")
