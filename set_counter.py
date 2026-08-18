import sqlite3

DATABASE = "trump_counter.db"

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

cursor.execute("""
    UPDATE counter
    SET total = 769
    WHERE id = 1
""")

connection.commit()
connection.close()

print("Counter restored to 769.")