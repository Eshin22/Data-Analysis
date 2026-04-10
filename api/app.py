from flask import Flask, jsonify, render_template
import psycopg2
import os

app = Flask(__name__)

def get_db_connection():
    conn = psycopg2.connect(os.environ.get('DATABASE_URL', 'postgresql://postgres:postgres@postgres:5432/Data Analysis Project'))
    return conn

@app.route('/')
def dashboard():
    return render_template('index.html')

@app.route('/health', methods=['GET'])
def health_check():
    try:
        conn = get_db_connection()
        conn.close()
        return jsonify({"status": "healthy", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

@app.route('/api/v1/transactions/summary', methods=['GET'])
def get_summary():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT category, COUNT(*), SUM(amount) FROM bronze.transactions GROUP BY category;")
        rows = cur.fetchall()
        
        results = [{"category": row[0], "count": row[1], "total_amount": float(row[2])} for row in rows]
        
        cur.close()
        conn.close()
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/v1/gold-insights', methods=['GET'])
def get_gold_summary():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT year, month, category, total_spending, average_transaction, transaction_count FROM gold.monthly_category_summary ORDER BY total_spending DESC;")
        rows = cur.fetchall()
        
        results = [{"year": row[0], "month": row[1], "category": row[2], "total_spending": float(row[3]), "average_transaction": float(row[4]), "transaction_count": row[5]} for row in rows]
        
        cur.close()
        conn.close()
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
