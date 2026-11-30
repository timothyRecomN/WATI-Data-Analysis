
import os
import json
import time
import requests

from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://live-mt-server.wati.io/api/ext/v3"
API_KEY = os.getenv("WATI_API_KEY")

if not API_KEY:
    raise ValueError("WATI_API_KEY is missing.")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "application/json"
}

PAGE_SIZE = 100
MAX_RETRIES = 5

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHECKPOINT_FILE = OUTPUT_DIR / "conversations_checkpoint.json"
FINAL_FILE = OUTPUT_DIR / "conversations.json"


def request_wati(url, params):

    for attempt in range(MAX_RETRIES):

        try:
            response = requests.get(
                url,
                headers=HEADERS,
                params=params,
                timeout=(10, 60)
            )

            if response.status_code == 200:
                return response.json()

            if response.status_code == 429 or response.status_code >= 500:

                if attempt == MAX_RETRIES - 1:
                    raise RuntimeError(
                        f"WATI request failed: HTTP {response.status_code}"
                    )

                retry_after = response.headers.get("Retry-After")

                try:
                    delay = (
                        float(retry_after)
                        if retry_after else 2 ** attempt
                    )
                except ValueError:
                    delay = 2 ** attempt

                time.sleep(min(max(delay, 1), 60))
                continue

            raise RuntimeError(
                f"WATI returned HTTP {response.status_code}: "
                f"{response.text[:1000]}"
            )

        except (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError
        ):

            if attempt == MAX_RETRIES - 1:
                raise RuntimeError(
                    "WATI connection failed after multiple retries."
                )

            delay = min(2 ** attempt, 60)

            print(
                f"Network error. Retrying in {delay} seconds... "
                f"Attempt {attempt + 1}/{MAX_RETRIES}"
            )

            time.sleep(delay)

    raise RuntimeError("WATI request failed.")


def save_checkpoint(conversations, last_page):

    checkpoint = {
        "last_completed_page": last_page,
        "total_conversations": len(conversations),
        "conversations": conversations
    }

    temp_file = CHECKPOINT_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(checkpoint, file, ensure_ascii=False)

    os.replace(temp_file, CHECKPOINT_FILE)


def load_checkpoint():

    if CHECKPOINT_FILE.exists():

        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as file:
            checkpoint = json.load(file)

        print("Existing checkpoint found.")

        return (
            checkpoint["conversations"],
            checkpoint["last_completed_page"] + 1
        )

    return [], 1


def get_conversations(page_number):

    url = f"{BASE_URL}/conversations"

    params = {
        "page_number": page_number,
        "page_size": PAGE_SIZE,
        "channel_type": "whatsapp"
    }

    return request_wati(url, params)


def main():

    conversations, page_number = load_checkpoint()

    print("Starting from page:", page_number)
    print("Previously retrieved:", len(conversations))

    # Prevent duplicate conversation IDs
    existing_ids = {
        str(item["id"])
        for item in conversations
        if item.get("id") is not None
    }

    while True:

        print(f"\nRetrieving page {page_number}...")

        data = get_conversations(page_number)

        page_data = data.get("conversation_list", [])

        if not page_data:
            print("No more conversations found.")
            break

        new_count = 0

        for conversation in page_data:

            conversation_id = conversation.get("id")

            if conversation_id is None:
                continue

            if str(conversation_id) not in existing_ids:

                conversations.append(conversation)
                existing_ids.add(str(conversation_id))
                new_count += 1

        # Save after every successful page
        save_checkpoint(conversations, page_number)

        print("Records returned:", len(page_data))
        print("New conversations:", new_count)
        print("Total unique conversations:", len(conversations))

        page_number += 1

        time.sleep(0.5)

    # Save final dataset
    with open(FINAL_FILE, "w", encoding="utf-8") as file:

        json.dump(
            conversations,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nExtraction completed!")
    print("Total unique conversations:", len(conversations))
    print("Saved to:", FINAL_FILE)


if __name__ == "__main__":
    main()
