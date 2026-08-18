import sqlite3

DATABASE = "trump_counter.db"
STARTING_TOTAL = 695


def get_connection():
    return sqlite3.connect(DATABASE)


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id TEXT UNIQUE NOT NULL,
            date TEXT,
            quote TEXT NOT NULL,
            source TEXT NOT NULL,
            url TEXT,
            verdict TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS counter (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            total INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO counter (id, total)
        VALUES (1, ?)
    """, (STARTING_TOTAL,))

    connection.commit()
    connection.close()


def get_total():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT total
        FROM counter
        WHERE id = 1
    """)

    result = cursor.fetchone()

    connection.close()

    if result:
        return result[0]

    return 0


def claim_exists(source_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id
        FROM claims
        WHERE source_id = ?
    """, (source_id,))

    result = cursor.fetchone()

    connection.close()

    return result is not None


def add_claim(source_id, date, quote, source, url, verdict):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO claims
        (source_id, date, quote, source, url, verdict)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        source_id,
        date,
        quote,
        source,
        url,
        verdict
    ))

    cursor.execute("""
        UPDATE counter
        SET total = total + 1
        WHERE id = 1
    """)

    connection.commit()
    connection.close()