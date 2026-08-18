import sqlite3
import requests
from bs4 import BeautifulSoup


DATABASE = "trump_counter.db"

FACTCHECK_URL = "https://www.factcheck.org/person/donald-trump/"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/142.0 Safari/537.36"
    )
}


def get_articles():

    print("Checking FactCheck.org...")

    response = requests.get(
        FACTCHECK_URL,
        headers=HEADERS,
        timeout=30
    )

    response.raise_for_status()

    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    articles = []

    for link in soup.find_all("a", href=True):

        href = link["href"]
        title = link.get_text(" ", strip=True)

        if not title:
            continue

        if "/2026/" not in href:
            continue

        if href.startswith("/"):
            href = "https://www.factcheck.org" + href

        if "factcheck.org/2026/" not in href:
            continue

        # Only keep articles that are actually about Trump.
        if "trump" not in title.lower() and "trump" not in href.lower():
            continue

        # Prevent duplicate URLs during this scrape.
        if any(article["url"] == href for article in articles):
            continue

        articles.append({
            "title": title,
            "url": href
        })

    return articles


def initialize_database():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            url TEXT UNIQUE NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS counter (
            id INTEGER PRIMARY KEY,
            total INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO counter
        (id, total)
        VALUES (1, 748)
    """)

    connection.commit()
    connection.close()


def get_total():

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT total
        FROM counter
        WHERE id = 1
    """)

    row = cursor.fetchone()

    connection.close()

    if row:
        return row[0]

    return 748


def claim_already_exists(url):

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    # Check the claims table.
    cursor.execute("""
        SELECT id
        FROM claims
        WHERE url = ?
        LIMIT 1
    """, (url,))

    result = cursor.fetchone()

    if result:
        connection.close()
        return True

    # Also check the articles table.
    cursor.execute("""
        SELECT id
        FROM articles
        WHERE url = ?
        LIMIT 1
    """, (url,))

    result = cursor.fetchone()

    connection.close()

    return result is not None

def save_article(title, url):

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    # Store the URL in the articles table too.
    cursor.execute("""
        INSERT OR IGNORE INTO articles
        (title, url)
        VALUES (?, ?)
    """, (title, url))

    connection.commit()
    connection.close()


def increase_counter(amount):

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE counter
        SET total = total + ?
        WHERE id = 1
    """, (amount,))

    connection.commit()

    cursor.execute("""
        SELECT total
        FROM counter
        WHERE id = 1
    """)

    total = cursor.fetchone()[0]

    connection.close()

    return total


def update_counter():

    initialize_database()

    old_total = get_total()

    articles = get_articles()

    print(
        f"Qualifying FactCheck.org articles found: "
        f"{len(articles)}"
    )

    new_articles = []

    for article in articles:

        # THIS is the important fix.
        #
        # The claims table already contains historical
        # fact-checks, so don't count them again.

        if claim_already_exists(article["url"]):
            continue

        new_articles.append(article)

    if new_articles:

        for article in new_articles:
            save_article(
                article["title"],
                article["url"]
            )

        new_total = increase_counter(
            len(new_articles)
        )

    else:

        new_total = old_total

    print()
    print("------------------------------")
    print(
        "New qualifying fact-checks:",
        len(new_articles)
    )
    print(
        "Current total:",
        new_total
    )
    print("------------------------------")

    for article in new_articles:

        print()
        print("NEW TRUMP FACT-CHECK:")
        print(article["title"])
        print(article["url"])

    return old_total, new_total, new_articles


if __name__ == "__main__":

    update_counter()