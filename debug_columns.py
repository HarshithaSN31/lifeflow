import sqlite3
import os

db_path = 'instance/blood_donation.db'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    for table in ['donor', 'blood_request']:
        print(f"\n--- {table} ---")
        c.execute(f"PRAGMA table_info({table})")
        for col in c.fetchall():
            print(col[1])
    conn.close()
else:
    print("Database does not exist")
