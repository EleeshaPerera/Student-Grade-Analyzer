
import sqlite3
from src.config import DATABASE_FILE

print("\n===== DATABASE INSPECTION =====")

print("\nDatabase location:")
print(DATABASE_FILE)

connection = sqlite3.connect(str(DATABASE_FILE))

cursor = connection.cursor()

# Get all tables
cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
""")

tables = cursor.fetchall()

print("\nAvailable tables:")

for table in tables:

    table_name = table[0]

    print(f"\n--- Table: {table_name} ---")

    # Get table columns
    cursor.execute(
        f"PRAGMA table_info({table_name})"
    )

    columns = cursor.fetchall()

    print("Columns:")

    for column in columns:
        print(column[1])

    # Get sample records
    cursor.execute(
        f"SELECT * FROM {table_name} LIMIT 5"
    )

    records = cursor.fetchall()

    print("\nSample records:")

    for record in records:
        print(record)

connection.close()

print("\n===== INSPECTION COMPLETED =====")
