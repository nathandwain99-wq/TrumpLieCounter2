import sqlite3

DATABASE = "trump_counter.db"

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

cursor.execute("""
    SELECT source_id, COUNT(*)
    FROM claims
    GROUP BY source_id
    HAVING COUNT(*) > 1
""")

duplicates = cursor.fetchall()

if duplicates:
    print("Duplicate source IDs found:")
    for source_id, count in duplicates:
        print(source_id, "->", count)
else:
    print("No duplicate source IDs found.")

connection.close()