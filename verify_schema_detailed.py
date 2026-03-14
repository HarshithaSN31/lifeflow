import sqlite3
import os

db_path = 'instance/blood_donation.db'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    for table in ['user', 'donor', 'blood_request']:
        print(f"\n--- Table: {table} ---")
        c.execute(f"PRAGMA table_info({table})")
        for col in c.fetchall():
            print(f"Name: {col[1]}, Type: {col[2]}")
    conn.close()
else:
    print("DB not found")
