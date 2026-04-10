CREATE DATABASE airflow;
CREATE DATABASE "Data Analysis Project";

\c "Data Analysis Project"

CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

CREATE TABLE IF NOT EXISTS bronze.transactions (
    id SERIAL PRIMARY KEY,
    transaction_id VARCHAR(50),
    user_id INT,
    amount DECIMAL(10,2),
    currency VARCHAR(10),
    category VARCHAR(50),
    merchant VARCHAR(100),
    transaction_date TIMESTAMP,
    raw_data JSONB,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
