import requests

from scraper import update_counter
from database import get_total


TOPIC = "trump-counter-nathan-847291"


def send_notification(old_total, new_total, new_articles):

    if not new_articles:
        return

    for article in new_articles:

        title = article.get(
            "title",
            "New Trump fact-check"
        )

        article_url = article.get(
            "url",
            ""
        )

        message = (
            f"Trump Counter: "
            f"{old_total:,} -> {new_total:,}\n\n"
            f"{title}\n\n"
            f"FactCheck.org:\n"
            f"{article_url}"
        )

        response = requests.post(
            f"https://ntfy.sh/{TOPIC}",
            data=message.encode("utf-8"),
            headers={
                "Title": "Trump Counter Increased",
                "Priority": "high",
                "Tags": "chart_with_upwards_trend"
            },
            timeout=20
        )

        response.raise_for_status()

        print("Phone notification sent.")
        print("Article:", title)


def main():

    print("Trump Counter cron check started.")

    try:

        old_total = get_total()

        print(
            f"Starting counter: {old_total}"
        )

        print()
        print("Checking for new fact-checks...")

        old_total, new_total, new_articles = update_counter()

        current_total = get_total()

        if current_total > old_total:

            print(
                f"COUNTER INCREASED: "
                f"{old_total} -> {current_total}"
            )

            send_notification(
                old_total,
                current_total,
                new_articles
            )

        else:

            print(
                f"No increase. "
                f"Current total: {current_total}"
            )

        print()
        print("Cron check complete.")

    except Exception as error:

        print(
            "ERROR:",
            error
        )

        raise


if __name__ == "__main__":
    main()