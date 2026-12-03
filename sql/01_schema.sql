-- =============================================================
-- Olist Brazilian E-Commerce: MySQL schema (MySQL 8+)
-- 9 tables, loaded by src/load_to_mysql.py
-- Safe to re-run: drops and recreates every table.
-- =============================================================

CREATE DATABASE IF NOT EXISTS olist
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE olist;

-- Drop children before parents
DROP TABLE IF EXISTS order_reviews;
DROP TABLE IF EXISTS order_payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS sellers;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS geolocation;
DROP TABLE IF EXISTS category_translation;

-- ---------- Lookup tables ----------
CREATE TABLE category_translation (
    product_category_name          VARCHAR(100) PRIMARY KEY,
    product_category_name_english  VARCHAR(100)
);

-- Many rows per zip prefix (several lat/lng points), so no primary key
CREATE TABLE geolocation (
    geolocation_zip_code_prefix  CHAR(5),
    geolocation_lat              DECIMAL(18,14),
    geolocation_lng              DECIMAL(18,14),
    geolocation_city             VARCHAR(100),
    geolocation_state            CHAR(2),
    INDEX idx_geo_zip (geolocation_zip_code_prefix)
);

-- ---------- Core entities ----------
-- customer_id is per order; customer_unique_id identifies the real person
CREATE TABLE customers (
    customer_id               CHAR(32) PRIMARY KEY,
    customer_unique_id        CHAR(32) NOT NULL,
    customer_zip_code_prefix  CHAR(5),
    customer_city             VARCHAR(100),
    customer_state            CHAR(2),
    INDEX idx_cust_unique (customer_unique_id)
);

CREATE TABLE sellers (
    seller_id               CHAR(32) PRIMARY KEY,
    seller_zip_code_prefix  CHAR(5),
    seller_city             VARCHAR(100),
    seller_state            CHAR(2)
);

-- Column names keep the original dataset's spelling ("lenght")
CREATE TABLE products (
    product_id                  CHAR(32) PRIMARY KEY,
    product_category_name       VARCHAR(100),
    product_name_lenght         INT,
    product_description_lenght  INT,
    product_photos_qty          INT,
    product_weight_g            INT,
    product_length_cm           INT,
    product_height_cm           INT,
    product_width_cm            INT,
    INDEX idx_prod_category (product_category_name)
);

-- ---------- Transactions ----------
CREATE TABLE orders (
    order_id                       CHAR(32) PRIMARY KEY,
    customer_id                    CHAR(32) NOT NULL,
    order_status                   VARCHAR(20),
    order_purchase_timestamp       DATETIME,
    order_approved_at              DATETIME,
    order_delivered_carrier_date   DATETIME,
    order_delivered_customer_date  DATETIME,
    order_estimated_delivery_date  DATETIME,
    INDEX idx_orders_purchase (order_purchase_timestamp),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE order_items (
    order_id             CHAR(32) NOT NULL,
    order_item_id        INT      NOT NULL,
    product_id           CHAR(32) NOT NULL,
    seller_id            CHAR(32) NOT NULL,
    shipping_limit_date  DATETIME,
    price                DECIMAL(10,2),
    freight_value        DECIMAL(10,2),
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id)   REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (seller_id)  REFERENCES sellers(seller_id)
);

CREATE TABLE order_payments (
    order_id              CHAR(32) NOT NULL,
    payment_sequential    INT      NOT NULL,
    payment_type          VARCHAR(20),
    payment_installments  INT,
    payment_value         DECIMAL(10,2),
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

-- review_id is NOT unique in the raw data (same review linked to
-- several orders), so the key is (review_id, order_id)
CREATE TABLE order_reviews (
    review_id                CHAR(32) NOT NULL,
    order_id                 CHAR(32) NOT NULL,
    review_score             TINYINT,
    review_comment_title     VARCHAR(255),
    review_comment_message   TEXT,
    review_creation_date     DATETIME,
    review_answer_timestamp  DATETIME,
    PRIMARY KEY (review_id, order_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);
