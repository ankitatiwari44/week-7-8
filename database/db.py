import sqlite3
import json

conn = sqlite3.connect("loan_system.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS applications(
id INTEGER PRIMARY KEY,
doc_type TEXT,
data TEXT,
decision TEXT
)
""")

def save_to_db(result):

    cur.execute("""
    INSERT INTO applications(doc_type,data,decision)
    VALUES(?,?,?)
    """,(
        result["doc_type"],
        json.dumps(result),
        result["decision"]
    ))

    conn.commit()