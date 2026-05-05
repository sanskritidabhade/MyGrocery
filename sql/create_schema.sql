-- MySQL-syntax DDL for the e-commerce star schema
-- Run against MySQL; this repo uses SQLite for portability during development

CREATE TABLE IF NOT EXISTS dim_date (
    date_key     INT           NOT NULL AUTO_INCREMENT,
    full_date    DATE          NOT NULL,
    year         SMALLINT      NOT NULL,
    quarter      TINYINT       NOT NULL,
    month        TINYINT       NOT NULL,
    month_name   VARCHAR(20)   NOT NULL,
    week_of_year TINYINT       NOT NULL,
    day_of_week  TINYINT       NOT NULL,
    day_name     VARCHAR(20)   NOT NULL,
    is_weekend   TINYINT(1)    NOT NULL,
    PRIMARY KEY (date_key)
);

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_key        INT          NOT NULL AUTO_INCREMENT,
    customer_id         VARCHAR(64)  NOT NULL,
    customer_unique_id  VARCHAR(64)  NOT NULL,
    zip_code_prefix     VARCHAR(10)  NOT NULL,
    city                VARCHAR(100) NOT NULL,
    state               CHAR(2)      NOT NULL,
    PRIMARY KEY (customer_key),
    UNIQUE KEY uq_customer_id (customer_id)
);

CREATE TABLE IF NOT EXISTS dim_product (
    product_key         INT           NOT NULL AUTO_INCREMENT,
    product_id          VARCHAR(64)   NOT NULL,
    category_portuguese VARCHAR(100)  NOT NULL,
    category_english    VARCHAR(100)  NOT NULL,
    weight_g            FLOAT,
    volume_cm3          FLOAT,
    PRIMARY KEY (product_key),
    UNIQUE KEY uq_product_id (product_id)
);

CREATE TABLE IF NOT EXISTS dim_store (
    store_key       INT           NOT NULL AUTO_INCREMENT,
    seller_id       VARCHAR(64)   NOT NULL,
    zip_code_prefix VARCHAR(10)   NOT NULL,
    city            VARCHAR(100)  NOT NULL,
    state           CHAR(2)       NOT NULL,
    PRIMARY KEY (store_key),
    UNIQUE KEY uq_seller_id (seller_id)
);

CREATE TABLE IF NOT EXISTS dim_region (
    region_key  INT          NOT NULL AUTO_INCREMENT,
    state       CHAR(2)      NOT NULL,
    region_name VARCHAR(50)  NOT NULL,
    PRIMARY KEY (region_key),
    UNIQUE KEY uq_state (state)
);

CREATE TABLE IF NOT EXISTS fact_sales (
    sale_key             INT           NOT NULL AUTO_INCREMENT,
    order_id             VARCHAR(64)   NOT NULL,
    order_item_id        INT           NOT NULL,
    customer_key         INT           NOT NULL,
    product_key          INT           NOT NULL,
    store_key            INT           NOT NULL,
    date_key             INT           NOT NULL,
    region_key           INT,
    price                DECIMAL(10,2) NOT NULL,
    freight_value        DECIMAL(10,2) NOT NULL,
    payment_value        DECIMAL(10,2) NOT NULL,
    payment_installments INT           NOT NULL,
    PRIMARY KEY (sale_key),
    FOREIGN KEY (customer_key) REFERENCES dim_customer (customer_key),
    FOREIGN KEY (product_key)  REFERENCES dim_product  (product_key),
    FOREIGN KEY (store_key)    REFERENCES dim_store     (store_key),
    FOREIGN KEY (date_key)     REFERENCES dim_date      (date_key),
    FOREIGN KEY (region_key)   REFERENCES dim_region    (region_key)
);

CREATE TABLE IF NOT EXISTS fact_returns (
    return_key   INT         NOT NULL AUTO_INCREMENT,
    order_id     VARCHAR(64) NOT NULL,
    customer_key INT         NOT NULL,
    date_key     INT,
    region_key   INT,
    order_status VARCHAR(30) NOT NULL,
    PRIMARY KEY (return_key),
    FOREIGN KEY (customer_key) REFERENCES dim_customer (customer_key),
    FOREIGN KEY (date_key)     REFERENCES dim_date     (date_key),
    FOREIGN KEY (region_key)   REFERENCES dim_region   (region_key)
);
