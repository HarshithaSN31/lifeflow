import sqlite3
import os

db_path = 'instance/blood_donation.db'

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("Checking blood_request table...")
    cursor.execute("PRAGMA table_info(blood_request)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if 'is_emergency' not in columns:
        print("Adding is_emergency to blood_request...")
        cursor.execute("ALTER TABLE blood_request ADD COLUMN is_emergency BOOLEAN DEFAULT 0")
    
    print("Checking donor table...")
    cursor.execute("PRAGMA table_info(donor)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if 'points' not in columns:
        print("Adding points to donor...")
        cursor.execute("ALTER TABLE donor ADD COLUMN points INTEGER DEFAULT 0")
        
    conn.commit()
    conn.close()
    print("Migration completed successfully!")
else:
    print("Database file not found. It will be created when the app runs.")
