import sqlite3

connection = sqlite3.connect("trump_counter.db")
cursor = connection.cursor()

columns = cursor.execute(
    "PRAGMA table_info(claims)"
).fetchall()

print("\nCLAIMS TABLE COLUMNS:\n")

for column in columns:
    print(column)

connection.close()