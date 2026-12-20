
import os
import json
import uuid
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONVERSATIONS_DIR = os.path.join(BASE_DIR, "conversations")

os.makedirs(CONVERSATIONS_DIR, exist_ok=True)


def create_conversation():
    conversation_id = str(uuid.uuid4())

    conversation = {
        "id": conversation_id,
        "title": "New Thought 🌸",
        "category": "My Thoughts",
        "created_at": datetime.now().isoformat(),
        "messages": [],
        "emotional_context": {
            "current_feeling": "",
            "current_situation": "",
            "support_preference": "",
            "last_updated": ""
        }
    }

    file_path = os.path.join(
        CONVERSATIONS_DIR,
        conversation_id + ".json"
    )

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(conversation, file, indent=4, ensure_ascii=False)

    return conversation


def save_conversation(conversation):
    # Support conversations created before emotional memory
    conversation.setdefault("emotional_context", {
        "current_feeling": "",
        "current_situation": "",
        "support_preference": "",
        "last_updated": ""
    })

    file_path = os.path.join(
        CONVERSATIONS_DIR,
        conversation["id"] + ".json"
    )

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(conversation, file, indent=4, ensure_ascii=False)


def load_conversation(conversation_id):
    file_path = os.path.join(
        CONVERSATIONS_DIR,
        conversation_id + ".json"
    )

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            conversation = json.load(file)

        # Add emotional context to older conversations
        conversation.setdefault("emotional_context", {
            "current_feeling": "",
            "current_situation": "",
            "support_preference": "",
            "last_updated": ""
        })

        return conversation

    except (FileNotFoundError, json.JSONDecodeError):
        return None


def get_all_conversations():
    conversations = []

    for filename in os.listdir(CONVERSATIONS_DIR):
        if filename.endswith(".json"):
            file_path = os.path.join(
                CONVERSATIONS_DIR,
                filename
            )

            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    conversation = json.load(file)

                    conversation.setdefault("emotional_context", {
                        "current_feeling": "",
                        "current_situation": "",
                        "support_preference": "",
                        "last_updated": ""
                    })

                    conversations.append(conversation)

            except (json.JSONDecodeError, OSError):
                continue

    conversations.sort(
        key=lambda item: item.get("created_at", ""),
        reverse=True
    )

    return conversations


def delete_conversation(conversation_id):
    file_path = os.path.join(
        CONVERSATIONS_DIR,
        conversation_id + ".json"
    )

    if os.path.exists(file_path):
        os.remove(file_path)
        return True

    return False


def update_conversation_title(conversation_id, title):
    conversation = load_conversation(conversation_id)

    if conversation is None:
        return False

    conversation["title"] = title
    save_conversation(conversation)

    return True
