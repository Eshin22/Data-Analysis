from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Add data_gen to python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data_gen')))

try:
    from generate_data import generate_transactions, load_to_postgres
    from transform_data import process_silver_layer, process_gold_layer
    
    def run_bronze_ingestion():
        df = generate_transactions(500)
        load_to_postgres(df)
        print("Successfully ingested recent simulated transactions to Bronze.")
        
    def run_silver_transformation():
        process_silver_layer()
        
    def run_gold_transformation():
        process_gold_layer()

except ImportError as e:
    def run_bronze_ingestion(): print(f"Could not import module: {e}")
    def run_silver_transformation(): print("Missing dependencies for Silver.")
    def run_gold_transformation(): print("Missing dependencies for Gold.")

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'finvision_data_pipeline',
    default_args=default_args,
    description='End-to-end Medallion Architecture (Bronze -> Silver -> Gold)',
    schedule_interval=timedelta(hours=1),
    catchup=False,
    tags=['FinVision', 'ETL']
) as dag:

    bronze_task = PythonOperator(
        task_id='ingest_bronze_layer',
        python_callable=run_bronze_ingestion,
    )
    
    silver_task = PythonOperator(
        task_id='transform_silver_layer',
        python_callable=run_silver_transformation,
    )
    
    gold_task = PythonOperator(
        task_id='aggregate_gold_layer',
        python_callable=run_gold_transformation,
    )

    # Medallion Architecture progression flow
    bronze_task >> silver_task >> gold_task
