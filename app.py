from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_NAME = 'aiotdb.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Create sensors table based on DIC3-2 specification
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                temp REAL DEFAULT 0.0,
                humid REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # In SQLite, to auto-update a timestamp on UPDATE, we need a trigger.
        cursor.execute('''
            CREATE TRIGGER IF NOT EXISTS trigger_sensors_updated_at
            AFTER UPDATE ON sensors
            FOR EACH ROW
            BEGIN
                UPDATE sensors SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
            END;
        ''')
        conn.commit()

# Initialize the database when the app starts
init_db()

@app.route('/addData', methods=['GET', 'POST'])
def add_data():
    # Attempt to get parameters from GET query or POST form/json
    temp = request.values.get('temp') or (request.json and request.json.get('temp')) if request.method == 'POST' else request.args.get('temp')
    humid = request.values.get('humid') or (request.json and request.json.get('humid')) if request.method == 'POST' else request.args.get('humid')
    
    if temp is not None and humid is not None:
        try:
            temp = float(temp)
            humid = float(humid)
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO sensors (temp, humid) VALUES (?, ?)",
                    (temp, humid)
                )
                conn.commit()
            return f"資料寫入成功！溫度: {temp}, 濕度: {humid}", 200
        except ValueError:
            return "錯誤: 參數必須為數值", 400
        except Exception as e:
            return f"錯誤: {e}", 500
    else:
        return "請提供 temp 與 humid 參數。範例: /addData?temp=25&humid=60", 400

@app.route('/getData', methods=['GET'])
def get_data():
    """Helper route to fetch data (optional but useful for testing)"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM sensors ORDER BY id DESC LIMIT 50")
            rows = cursor.fetchall()
            data = [dict(ix) for ix in rows]
            return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
