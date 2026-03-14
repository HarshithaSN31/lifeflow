from app import app, db
from sqlalchemy import inspect

with app.app_context():
    inspector = inspect(db.engine)
    for table_name in ['blood_request', 'donor']:
        print(f"Table: {table_name}")
        columns = [c['name'] for c in inspector.get_columns(table_name)]
        print(f"Columns: {columns}")
