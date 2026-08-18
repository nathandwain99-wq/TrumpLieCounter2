import os
import sqlite3
import requests
from bs4 import BeautifulSoup

from database import (
    initialize_database,
    get_total,
    get_connection
)


DATABASE_URL = os.getenv("DATABASE_URL")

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

        if (
            "trump" not in title.lower()
            and "trump" not in href.lower()
        ):
            continue

        if any(
            article["url"] == href
            for article in articles
        ):
            continue

        articles.append({
            "title": title,
            "url": href
        })

    return articles


def claim_already_exists(url):

    connection = get_connection()
    cursor = connection.cursor()

    if DATABASE_URL:

        cursor.execute("""
            SELECT id
            FROM claims
            WHERE url = %s
            LIMIT 1
        """, (url,))

    else:

        cursor.execute("""
            SELECT id
            FROM claims
            WHERE url = ?
            LIMIT 1
        """, (url,))

    result = cursor.fetchone()

    connection.close()

    return result is not None


def save_article(title, url):

    connection = get_connection()
    cursor = connection.cursor()

    if DATABASE_URL:

        cursor.execute("""
            INSERT INTO claims
            (source_id, date, quote, source, url, verdict)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (source_id) DO NOTHING
        """, (
            url,
            None,
            title,
            "FactCheck.org",
            url,
            "Qualifying"
        ))

    else:

        cursor.execute("""
            INSERT OR IGNORE INTO claims
            (source_id, date, quote, source, url, verdict)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            url,
            None,
            title,
            "FactCheck.org",
            url,
            "Qualifying"
        ))

    connection.commit()
    connection.close()


def increase_counter(amount):

    connection = get_connection()
    cursor = connection.cursor()

    if DATABASE_URL:

        cursor.execute("""
            UPDATE counter
            SET total = total + %s
            WHERE id = 1
        """, (amount,))

    else:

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

    result = cursor.fetchone()

    connection.close()

    if result:
        return result[0]

    return 0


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

        if claim_already_exists(
            article["url"]
        ):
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

    return (
        old_total,
        new_total,
        new_articles
    )


if __name__ == "__main__":

    update_counter()