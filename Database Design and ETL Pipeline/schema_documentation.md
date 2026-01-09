# Database Schema Documentation

## 1. Entity–Relationship Description (Text Format)

### ENTITY: customers
**Purpose:** Stores customer information

**Attributes:**
- `customer_id` – Unique identifier for each customer (Primary Key)
- `first_name` – Customer’s first name
- `last_name` – Customer’s last name
- `email` – Customer’s email address (unique)
- `phone` – Customer’s contact number
- `address` – Customer’s residential address

**Relationships:**
- One customer can place **MANY** orders (1:M relationship with `orders` table)

---

### ENTITY: orders
**Purpose:** Stores order details placed by customers

**Attributes:**
- `order_id` – Unique identifier for each order (Primary Key)
- `order_date` – Date the order was placed
- `customer_id` – References the customer who placed the order (Foreign Key)
- `total_amount` – Total monetary value of the order

**Relationships:**
- Each order belongs to **ONE** customer (M:1 relationship with `customers`)
- One order can have **MANY** order items (1:M relationship with `order_items`)

---

### ENTITY: order_items
**Purpose:** Stores individual items within an order

**Attributes:**
- `order_item_id` – Unique identifier (Primary Key)
- `order_id` – References the related order (Foreign Key)
- `product_id` – References the product (Foreign Key)
- `quantity` – Number of units ordered
- `unit_price` – Price per unit at the time of order

---

### ENTITY: products
**Purpose:** Stores product information

**Attributes:**
- `product_id` – Unique identifier (Primary Key)
- `product_name` – Name of the product
- `price` – Current price of the product

---

## 2. Normalization Explanation (3NF)

This database schema is designed in **Third Normal Form (3NF)** to ensure data integrity and eliminate redundancy. The design satisfies **First Normal Form (1NF)** because all attributes contain atomic values and there are no repeating groups or multi-valued fields. Each table has a clearly defined primary key that uniquely identifies each record.

The schema meets **Second Normal Form (2NF)** by ensuring that all non-key attributes are fully functionally dependent on the entire primary key. For example, in the `order_items` table, attributes such as `quantity` and `unit_price` depend solely on `order_item_id` and not partially on `order_id` or `product_id`.

The design satisfies **Third Normal Form (3NF)** because there are no transitive dependencies. Non-key attributes do not depend on other non-key attributes. Customer details are stored only in the `customers` table, and product pricing information is stored only in the `products` table. Other tables reference this data using foreign keys.

**Functional dependencies include:**
- `customer_id → first_name, last_name, email, phone, address`
- `order_id → order_date, customer_id, total_amount`
- `product_id → product_name, price`

This design prevents **update anomalies** by storing each fact in a single location, **insert anomalies** by allowing independent insertion of customers and products, and **delete anomalies** by ensuring that deleting an order does not remove customer or product data.

---

## 3. Sample Data Representation

### customers

| customer_id | first_name | last_name | email             | phone        | address  |
|------------|-----------|-----------|-------------------|--------------|----------|
| 1          | John      | Doe       | john@example.com  | 0712345678   | Nairobi  |
| 2          | Amina     | Ali       | amina@example.com | 0723456789   | Mombasa  |

---

### orders

| order_id | order_date | customer_id | total_amount |
|---------|------------|-------------|--------------|
| 101     | 2025-03-01 | 1           | 4500.00      |
| 102     | 2025-03-02 | 2           | 3200.00      |

---

### order_items

| order_item_id | order_id | product_id | quantity | unit_price |
|--------------|----------|------------|----------|------------|
| 1            | 101      | 201        | 2        | 1500.00    |
| 2            | 102      | 202        | 1        | 3200.00    |

---

### products

| product_id | product_name | price   |
|-----------|--------------|---------|
| 201       | Laptop Bag   | 1500.00 |
| 202       | Headphones   | 3200.00 |
