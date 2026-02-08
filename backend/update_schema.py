import sqlite3
from sqlmodel import SQLModel, create_engine
try:
    from models.task import Task
except ImportError:
    from .models.task import Task
import os

# Database path
db_path = 'todo_app.db'
db_url = f"sqlite:///{db_path}"

print("Connecting to database...")
engine = create_engine(db_url)

# Reflect the current table structure
from sqlalchemy import inspect
inspector = inspect(engine)

existing_columns = inspector.get_columns('tasks')
print("\nExisting columns in tasks table:")
for col in existing_columns:
    print(f"  - {col['name']} ({col['type']})")

# Check if new columns exist
new_columns = ['due_date', 'priority', 'category', 'status']
missing_columns = []

for col_name in new_columns:
    if not any(col['name'] == col_name for col in existing_columns):
        missing_columns.append(col_name)

if missing_columns:
    print(f"\nMissing columns: {missing_columns}")
    
    # Connect directly with sqlite3 to add missing columns
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    for col in missing_columns:
        try:
            if col == 'priority':
                cursor.execute("ALTER TABLE tasks ADD COLUMN priority VARCHAR(20) DEFAULT 'medium';")
                print(f"Added {col} column with default 'medium'")
            elif col == 'status':
                cursor.execute("ALTER TABLE tasks ADD COLUMN status VARCHAR(20) DEFAULT 'pending';")
                print(f"Added {col} column with default 'pending'")
            elif col == 'due_date':
                cursor.execute("ALTER TABLE tasks ADD COLUMN due_date DATETIME;")
                print(f"Added {col} column")
            elif col == 'category':
                cursor.execute("ALTER TABLE tasks ADD COLUMN category VARCHAR(50);")
                print(f"Added {col} column")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e):
                print(f"Column {col} already exists")
            else:
                print(f"Error adding {col}: {e}")
    
    conn.commit()
    conn.close()
    print("\nDatabase schema updated successfully!")
else:
    print("\nAll required columns already exist!")

# Now try to recreate the table properly with SQLModel
print("\nVerifying table structure with SQLModel...")
try:
    try:
        from database.db import engine as db_engine
    except ImportError:
        from .database.db import engine as db_engine
    SQLModel.metadata.create_all(bind=db_engine)
    print("SQLModel metadata synchronized successfully!")
except Exception as e:
    print(f"Error synchronizing with SQLModel: {e}")