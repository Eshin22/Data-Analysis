import pandas as pd
from sqlalchemy import create_engine

def get_engine():
    # Helper to connect to the "Data Analysis Project" database within the Docker network
    return create_engine('postgresql+psycopg2://postgres:postgres@postgres:5432/Data Analysis Project')

def process_silver_layer():
    engine = get_engine()
    
    print("Extracting from Bronze Layer...")
    # Extract: Read raw data from the bronze layer
    df = pd.read_sql('SELECT * FROM bronze.transactions', engine)
    
    print("Transforming to Silver Layer (Cleaning & Formatting)...")
    # Transform: Deduplicate by transaction_id to ensure idempotency
    df.drop_duplicates(subset=['transaction_id'], inplace=True)
    
    # Transform: Ensure correct datetime formatting and extract useful BI features
    df['transaction_date'] = pd.to_datetime(df['transaction_date'])
    df['year'] = df['transaction_date'].dt.year
    df['month'] = df['transaction_date'].dt.month
    df['day'] = df['transaction_date'].dt.day
    df['day_of_week'] = df['transaction_date'].dt.day_name()
    
    # Drop the raw_data (JSON) payload as the Database API can't adapt dictionaries natively 
    # via to_sql, and Silver layer doesn't need unstructured data anyway.
    if 'raw_data' in df.columns:
        df.drop(columns=['raw_data'], inplace=True)
    
    # Load: Push refined data to the silver schema
    df.to_sql('transactions', engine, schema='silver', if_exists='replace', index=False)
    print(f"✅ Successfully loaded {len(df)} cleaned records into silver.transactions")

def process_gold_layer():
    engine = get_engine()
    
    print("Extracting from Silver Layer...")
    # Extract: Read from the cleaned silver layer
    df = pd.read_sql('SELECT * FROM silver.transactions', engine)
    
    print("Transforming to Gold Layer (Business Aggregations)...")
    # Transform: Aggregate data for Business Intelligence dashboards (e.g. Power BI)
    gold_df = df.groupby(['year', 'month', 'category', 'currency']).agg(
        total_spending=('amount', 'sum'),
        average_transaction=('amount', 'mean'),
        transaction_count=('transaction_id', 'count')
    ).reset_index()
    
    # Clean up formatting for Power BI (rounding decimals)
    gold_df['total_spending'] = gold_df['total_spending'].round(2)
    gold_df['average_transaction'] = gold_df['average_transaction'].round(2)
    
    # Load: Push aggregated data to the gold schema
    gold_df.to_sql('monthly_category_summary', engine, schema='gold', if_exists='replace', index=False)
    print(f"✅ Successfully loaded {len(gold_df)} aggregated business metrics into gold.monthly_category_summary")

if __name__ == "__main__":
    process_silver_layer()
    process_gold_layer()
