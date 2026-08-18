import sqlite3

DATABASE = "trump_counter.db"

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

# Remove duplicate articles, keeping the newest record.
cursor.execute("""
    DELETE FROM claims
    WHERE id NOT IN (
        SELECT MAX(id)
        FROM claims
        GROUP BY source_id
    )
""")

# Recalculate Trump-related status from the title.
cursor.execute("""
    UPDATE claims
    SET trump_related = CASE
        WHEN lower(quote) LIKE '%trump%'
        THEN 1
        ELSE 0
    END
""")

connection.commit()

# Count the remaining records.
cursor.execute("""
    SELECT COUNT(*)
    FROM claims
""")

total_records = cursor.fetchone()[0]

# Count Trump records.
cursor.execute("""
    SELECT COUNT(*)
    FROM claims
    WHERE trump_related = 1
""")

trump_records = cursor.fetchone()[0]

print()
print("Database cleaned.")
print("Unique records:", total_records)
print("Trump-related records:", trump_records)

connection.close()