import os
import sqlite3

# Render will provide DATABASE_URL.
# If it isn't present, we use the local SQLite database.
DATABASE_URL = os.getenv("DATABASE_URL")

DATABASE = "trump_counter.db"
STARTING_TOTAL = 772


def get_connection():
    if DATABASE_URL:
        import psycopg2
        return psycopg2.connect(DATABASE_URL)

    return sqlite3.connect(DATABASE)


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    if DATABASE_URL:
        # PostgreSQL
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS claims (
                id SERIAL PRIMARY KEY,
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
                id INTEGER PRIMARY KEY,
                total INTEGER NOT NULL
            )
        """)

        cursor.execute("""
            INSERT INTO counter (id, total)
            VALUES (1, %s)
            ON CONFLICT (id) DO NOTHING
        """, (STARTING_TOTAL,))

    else:
        # Local SQLite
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
        WHERE source_id = %s
    """ if DATABASE_URL else """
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

    if DATABASE_URL:
        cursor.execute("""
            INSERT INTO claims
            (source_id, date, quote, source, url, verdict)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            source_id,
            date,
            quote,
            source,
            url,
            verdict
        ))

    else:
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

def get_latest_claim():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT quote, source, url
        FROM claims
        ORDER BY id DESC
        LIMIT 1
    """)

    result = cursor.fetchone()

    connection.close()

    return result