import uuid
import random
from datetime import datetime, timedelta
import pandas as pd
from faker import Faker
from sqlalchemy import create_engine
import json

fake = Faker()

def generate_transactions(num_records=100):
    categories = ['Groceries', 'Utilities', 'Entertainment', 'Dining', 'Travel', 'Healthcare', 'Retail']
    currencies = ['USD', 'EUR', 'GBP']
    
    transactions = []
    
    for _ in range(num_records):
        txn_id = str(uuid.uuid4())
        txn = {
            'transaction_id': txn_id,
            'user_id': random.randint(1000, 9999),
            'amount': round(random.uniform(5.0, 1500.0), 2),
            'currency': random.choice(currencies),
            'category': random.choice(categories),
            'merchant': fake.company(),
            'transaction_date': fake.date_time_between(start_date='-30d', end_date='now').isoformat()
        }
        
        # Raw JSON payload to mimic raw bronze data
        raw_data = json.dumps(txn)
        
        transactions.append({
            'transaction_id': txn['transaction_id'],
            'user_id': txn['user_id'],
            'amount': txn['amount'],
            'currency': txn['currency'],
            'category': txn['category'],
            'merchant': txn['merchant'],
            'transaction_date': txn['transaction_date'],
            'raw_data': raw_data
        })
        
    return pd.DataFrame(transactions)

def load_to_postgres(df):
    # Use postgresql connection for 'Data Analysis Project'
    engine = create_engine('postgresql+psycopg2://postgres:postgres@postgres:5432/Data Analysis Project')
    df.to_sql('transactions', engine, schema='bronze', if_exists='append', index=False)
    print(f"Ingested {len(df)} records into bronze.transactions")

if __name__ == "__main__":
    df = generate_transactions(500)
    load_to_postgres(df)
