
import os
import time
import requests
from dotenv import load_dotenv
from urllib.parse import quote

load_dotenv()

BASE_URL = "https://live-mt-server.wati.io/api/ext/v3"
API_KEY = os.getenv("WATI_API_KEY")

if not API_KEY:
    raise ValueError("WATI_API_KEY is missing.")

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "application/json"
}


def request_wati(url, params):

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
            print("HTTP Status:", response.status_code)
            print("WATI Response:", response.text[:2000])
            raise RuntimeError("WATI API request failed.")

        return response.json()

    raise RuntimeError("Request failed after retries.")


def get_conversations():

    url = f"{BASE_URL}/conversations"

    params = {
        "page_number": 1,
        "page_size": 10,
        "channel_type": "whatsapp"
    }

    return request_wati(url, params)


def get_messages(conversation_id):

    target = quote(str(conversation_id), safe="")

    url = f"{BASE_URL}/conversations/{target}/messages"

    params = {
        "page_number": 1,
        "page_size": 10
    }

    return request_wati(url, params)


if __name__ == "__main__":

    # Step 1: Retrieve conversations
    conversation_data = get_conversations()

    conversations = conversation_data.get("conversation_list", [])

    print("Conversations retrieved:", len(conversations))

    if not conversations:
        print("No conversations found.")
        raise SystemExit

    # Step 2: Select first conversation
    first_conversation = conversations[0]

    conversation_id = first_conversation.get("id")

    if not conversation_id:
        raise ValueError("Conversation ID is missing.")

    print("Conversation ID found:", True)

    # Step 3: Retrieve messages
    message_data = get_messages(conversation_id)

    print("\nMessage retrieval successful!")

    print("Response fields:", list(message_data.keys()))

    # Step 4: Inspect message structure
    for key, value in message_data.items():

        if isinstance(value, list):

            print(f"{key}: {len(value)} records")

            if value and isinstance(value[0], dict):
                print("Message fields:", list(value[0].keys()))

        else:
            print(f"{key}: {type(value).__name__}")
