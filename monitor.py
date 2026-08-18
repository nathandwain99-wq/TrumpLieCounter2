import time
import requests

from scraper import update_counter
from database import get_total


TOPIC = "trump-counter-nathan-847291"
CHECK_INTERVAL = 10 * 60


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
            f"Trump Counter: {old_total:,} -> {new_total:,}\n\n"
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


print("Trump Counter monitor started.")
print("Checking every 10 minutes.")
print()

last_total = get_total()

print(
    f"Starting counter: {last_total}"
)

while True:

    try:

        print()
        print("Checking for new fact-checks...")

        old_total, new_total, new_articles = update_counter()

        if new_total > old_total:

            print(
                f"COUNTER INCREASED: "
                f"{old_total} -> {new_total}"
            )

            send_notification(
                old_total,
                new_total,
                new_articles
            )

            last_total = new_total

        else:

            print(
                f"No increase. "
                f"Current total: {new_total}"
            )

            last_total = new_total

    except Exception as error:

        print("ERROR:", error)

    print()
    print(
        "Next check in 10 minutes..."
    )

    time.sleep(CHECK_INTERVAL)