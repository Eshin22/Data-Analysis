# FinVision – Enterprise-Grade Predictive Data Pipeline

## 1. Executive Summary
FinVision is an end-to-end data engineering and analytics ecosystem designed to transform raw financial transactions into actionable business intelligence. It simulates a high-frequency financial environment, processes data through a modern Medallion Architecture, and outputs dynamic analytics directly into a sleek Web UI and third-party tools like Power BI and Tableau.

## 2. System Architecture
- **Data Generation Engine:** Custom Python engine (`Faker`, `NumPy`) simulating real-world transaction patterns.
- **Orchestration:** Containerized Apache Airflow sequence (`finvision_data_pipeline`).
- **Data Lakehouse (PostgreSQL):** Medallion schema pipeline separating unstructured data from purely formatted business summaries.
- **Backend API:** Python Flask pipeline to securely interact with the analytics natively.
- **Frontend UI:** Responsive, AI-styled Glassmorphism dashboard leveraging `Chart.js` for dynamic data visualization.
- **Machine Learning Integration:** PyTorch predictive regression layout in `models/` aimed at projecting spending tendencies over time.

## 3. The Medallion Data Strategy
The raw data is strictly segregated within isolated schemas in the localized PostgreSQL database (`"Data Analysis Project"`):
*   🥉 **Bronze Layer (`bronze.transactions`):** Immutable storage of massive, raw JSON payload transaction logs. 
*   🥈 **Silver Layer (`silver.transactions`):** Filtered natively by Airflow. JSON dictionary blobs are stripped, string date formats are parsed out into distinct chronological entities (Year, Month, Day_Of_Week), and ID deduplication enforced.
*   🥇 **Gold Layer (`gold.monthly_category_summary`):** High-performance OLAP queries mathematically aggregated and specifically optimized for Business Intelligence charts.

## 4. Setup & Deployment
Run this entire full-stack ecosystem instantly via Docker Orchestration:
```bash
docker-compose up -d --build
```
This executes the isolated environments and concurrently boots up PostgreSQL, the Airflow Web UI & Scheduler, and the Flask Front-end App layer.

#### Booting the Pipeline:
1. Navigate to the Apache Airflow admin suite at `http://localhost:8080`.
2. Toggle the `finvision_data_pipeline` and trigger it iteratively. Let Airflow seamlessly extract, transform, and load the dataset into cleanly formatted partitions.

## 5. Web Application Dashboard
To avoid relying heavily on third-party Business Intelligence software, FinVision boasts an internal Front-end graphical user interface! 

Navigate to **`http://localhost:5000`** in your browser to view the dynamic dashboard. 
The custom UI serves a sleek dark-mode architecture populated with CSS micro-animations. It performs async Javascript `fetch()` requests specifically to the internal FLASK API (`/api/v1/gold-insights`), rendering complex `Chart.js` components autonomously based on the loaded analytics.

## 6. Connecting BI Tools (Tableau / Power BI)
Because the final stage of transformations guarantees pristine logic in the `Gold` layer structure, injecting those tables externally is extremely simple:
1. Use the standard **PostgreSQL connector** natively inside Tableau or Power BI.
2. Enter the localized Docker credentials securely:
   - **Host/Server:** `localhost`
   - **Port:** `5432`
   - **Database:** `Data Analysis Project`
   - **Username:** `postgres`
   - **Password:** `postgres`
3. In the Navigator view, drill down to the **`gold`** schema directory and import exactly the `monthly_category_summary` table to build flawless drag-and-drop visuals.
