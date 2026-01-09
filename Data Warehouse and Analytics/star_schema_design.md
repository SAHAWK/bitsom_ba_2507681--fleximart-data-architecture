# Star Schema Design – FlexiMart Sales Data Warehouse

## Section 1: Schema Overview

### FACT TABLE: `fact_sales`

**Grain:**  
One row per product per order line item.

**Business Process:**  
Sales transactions at FlexiMart.

**Measures (Numeric Facts):**
- quantity_sold: Number of units sold per line item  
- unit_price: Price per unit at the time of sale  
- discount_amount: Discount applied to the line item  
- total_amount: Final sales amount  
  *(quantity_sold × unit_price − discount_amount)*

**Foreign Keys:**
- date_key → dim_date
- product_key → dim_product
- customer_key → dim_customer

---

### DIMENSION TABLE: `dim_date`

**Purpose:**  
Provides time-based context for analyzing sales trends.

**Type:**  
Conformed dimension.

**Attributes:**
- date_key (PK): Surrogate key (YYYYMMDD)  
- full_date: Actual calendar date  
- day_of_week: Monday, Tuesday, etc.  
- month: Numeric month (1–12)  
- month_name: January, February, etc.  
- quarter: Q1, Q2, Q3, Q4  
- year: Calendar year  
- is_weekend: Boolean  

---

### DIMENSION TABLE: `dim_product`

**Purpose:**  
Stores descriptive details about products sold.

**Attributes:**
- product_key (PK): Surrogate key  
- product_id: Natural product identifier  
- product_name: Name of the product  
- category: Product category  
- brand: Manufacturer or brand  
- unit_cost: Cost price  

---

### DIMENSION TABLE: `dim_customer`

**Purpose:**  
Captures customer-related attributes.

**Attributes:**
- customer_key (PK): Surrogate key  
- customer_id: Natural customer identifier  
- customer_name: Full name  
- gender: Gender  
- city: City  
- state: State/Region  
- customer_segment: Retail, Wholesale, etc.  

---

## Section 2: Design Decisions

The chosen granularity is at the transaction line-item level, meaning each row in the fact table represents a single product within an order. This level of detail provides maximum analytical flexibility, allowing aggregation by product, customer, or time. It supports detailed reporting such as product performance and customer purchasing behavior.

Surrogate keys are used instead of natural keys to ensure stability and consistency. Natural keys may change or be duplicated across systems, while surrogate keys remain immutable and improve join performance.

This star schema supports drill-down and roll-up operations by separating measures from dimensions. Users can drill down from year to day using the date dimension or roll up product sales to category and brand levels.

---

## Section 3: Sample Data Flow

**Source Transaction:**  
Order #101, Customer "John Doe", Product "Laptop", Qty: 2, Price: 50,000

**Data Warehouse Representation:**

**fact_sales**
```
date_key: 20240115  
product_key: 5  
customer_key: 12  
quantity_sold: 2  
unit_price: 50000  
discount_amount: 0  
total_amount: 100000
```

**dim_date**
```
date_key: 20240115  
full_date: 2024-01-15  
month: 1  
quarter: Q1
```

**dim_product**
```
product_key: 5  
product_name: Laptop  
category: Electronics
```

**dim_customer**
```
customer_key: 12  
customer_name: John Doe  
city: Mumbai
```
