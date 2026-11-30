
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://live-mt-server.wati.io/api/ext/v3"
API_KEY = os.getenv("WATI_API_KEY")

if not API_KEY:
    raise ValueError("WATI_API_KEY is missing.")

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "application/json"
}


def get_conversations(page_number=1, page_size=10):

    url = f"{BASE_URL}/conversations"

    params = {
        "page_number": page_number,
        "page_size": page_size,
        "channel_type": "whatsapp"
    }

    for attempt in range(4):

        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=30
        )

        if response.status_code == 429 or response.status_code >= 500:

            if attempt == 3:
                raise RuntimeError(
                    f"WATI request failed: HTTP {response.status_code}"
                )

            retry_after = response.headers.get("Retry-After")

            try:
                delay = float(retry_after) if retry_after else 2 ** attempt
            except ValueError:
                delay = 2 ** attempt

            time.sleep(min(max(delay, 1), 60))
            continue

        if response.status_code != 200:
            raise RuntimeError(
                f"HTTP {response.status_code}: {response.text[:1000]}"
            )

        return response.json()

    raise RuntimeError("Unable to retrieve conversations.")


if __name__ == "__main__":

    data = get_conversations()

    conversations = data.get("conversation_list", [])

    print("WATI API connection successful!")
    print("Current page:", data.get("page_number"))
    print("Conversations retrieved:", len(conversations))

    if conversations:

        first_conversation = conversations[0]

        print("\nFirst conversation information:")
        print("ID exists:", bool(first_conversation.get("id")))
        print("ID type:", type(first_conversation.get("id")).__name__)
        print("Channel type:", first_conversation.get("channel_type"))

    else:
        print("No conversations found.")
