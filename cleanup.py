import sqlite3

DATABASE = "trump_counter.db"

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

cursor.execute("""
    UPDATE claims
    SET trump_related = 1
    WHERE lower(quote) LIKE '%trump%'
""")

connection.commit()

cursor.execute("""
    SELECT COUNT(*)
    FROM claims
    WHERE trump_related = 1
""")

count = cursor.fetchone()[0]

connection.close()

print("Trump-related entries:", count)