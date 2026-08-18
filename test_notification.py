import requests

TOPIC = "trump-counter-nathan-847291"

message = """TEST ONLY

Trump Counter notification system is working.

This is NOT a real counter increase.
"""

response = requests.post(
    f"https://ntfy.sh/{TOPIC}",
    data=message.encode("utf-8"),
    headers={
        "Title": "Trump Counter Test",
        "Priority": "high",
        "Tags": "white_check_mark"
    },
    timeout=20
)

print("Notification sent.")
print("HTTP status:", response.status_code)