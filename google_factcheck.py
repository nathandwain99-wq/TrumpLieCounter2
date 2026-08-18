import os
import sqlite3
import requests
from dotenv import load_dotenv


load_dotenv()

API_KEY = os.getenv("GOOGLE_FACTCHECK_API_KEY")

DATABASE = "trump_counter.db"

API_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"


def search_claims(query="Donald Trump", page_size=100):

    if not API_KEY:
        raise RuntimeError(
            "GOOGLE_FACTCHECK_API_KEY was not found in .env"
        )

    params = {
        "key": API_KEY,
        "query": query,
        "pageSize": page_size,
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=30
    )

    if response.status_code != 200:
        print("Google Fact Check API error:")
        print("Status:", response.status_code)
        print(response.text)
        return {}

    return response.json()


def run():

    print()
    print("=" * 50)
    print("TRUMP LIE COUNTER")
    print("Google Fact Check Importer")
    print("=" * 50)
    print()

    print("Searching Google Fact Check...")
    print()

    data = search_claims("Donald Trump")

    claims = data.get("claims", [])

    print("Google claims returned:", len(claims))
    print()

    # Open ONE database connection for the entire import.
    connection = sqlite3.connect(
        DATABASE,
        timeout=30
    )

    cursor = connection.cursor()

    new_entries = 0
    duplicates = 0
    errors = 0

    for claim in claims:

        claim_text = claim.get("text", "")

        reviews = claim.get("claimReview", [])

        for review in reviews:

            title = review.get("title", "")
            url = review.get("url", "")
            verdict = review.get("textualRating", "")
            review_date = review.get("reviewDate", "")

            publisher = review.get("publisher", {})

            if isinstance(publisher, dict):
                source = publisher.get("name", "")
            else:
                source = ""

            # We need a URL to identify the fact-check.
            if not url:
                continue

            # --------------------------------------------------
            # CHECK FOR EXISTING URL
            # --------------------------------------------------

            existing = cursor.execute(
                "SELECT id FROM claims WHERE url = ?",
                (url,)
            ).fetchone()

            if existing:
                duplicates += 1
                continue

            # --------------------------------------------------
            # UNIQUE SOURCE ID
            # --------------------------------------------------

            source_id = f"google_factcheck_{url}"

            try:

                cursor.execute(
                    """
                    INSERT INTO claims
                    (
                        source_id,
                        date,
                        quote,
                        source,
                        url,
                        verdict,
                        trump_related
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        source_id,
                        review_date,
                        claim_text,
                        source,
                        url,
                        verdict,
                        1
                    )
                )

                connection.commit()

                new_entries += 1

                print("ADDED:")
                print("Claim:", claim_text)
                print("Source:", source)
                print("Verdict:", verdict)
                print()

            except sqlite3.IntegrityError as error:

                connection.rollback()

                errors += 1

                print("DATABASE ERROR:")
                print(error)
                print()

            except sqlite3.OperationalError as error:

                connection.rollback()

                errors += 1

                print("DATABASE ERROR:")
                print(error)
                print()

    connection.close()

    print("=" * 50)
    print("IMPORT COMPLETE")
    print("=" * 50)
    print()
    print("Google results:", len(claims))
    print("New entries:", new_entries)
    print("Duplicates skipped:", duplicates)
    print("Database errors:", errors)
    print()


if __name__ == "__main__":
    run()