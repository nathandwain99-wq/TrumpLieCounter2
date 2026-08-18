import sqlite3

DATABASE = "trump_counter.db"

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

cursor.execute("""
    SELECT id, quote, url, trump_related
    FROM claims
    ORDER BY id DESC
""")

rows = cursor.fetchall()

for row in rows:
    print()
    print("ID:", row[0])
    print("TITLE:", row[1])
    print("URL:", row[2])
    print("TRUMP FLAG:", row[3])

connection.close()

print()
print("Total records:", len(rows))