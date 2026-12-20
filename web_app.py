
import json
import os
from datetime import datetime

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from google.genai import types

load_dotenv()

from elora_app import (
    client,
    MODEL,
    create_instructions,
    generate_title,
    manage_personal_memory
)

from conversation_manager import (
    create_conversation,
    save_conversation,
    load_conversation,
    get_all_conversations,
    update_conversation_title,
    delete_conversation
)


app = Flask(__name__)
from flask_cors import CORS

CORS(app, resources={
    r"/*": {
        "origins": ["https://hansika0103.github.io"]
    }
})

active_chats = {}


# --------------------------------
# DEFAULT EMOTIONAL CONTEXT
# --------------------------------

def get_default_emotional_context():
    return {
        "current_feeling": "",
        "current_situation": "",
        "support_preference": "",
        "last_updated": ""
    }


# --------------------------------
# CREATE GEMINI CHAT
# --------------------------------

def create_gemini_chat(conversation):

    history = []

    for message in conversation.get("messages", [])[-30:]:
        history.append(
            types.Content(
                role=message["role"],
                parts=[types.Part(text=message["text"])]
            )
        )

    emotional_context = conversation.get(
        "emotional_context",
        get_default_emotional_context()
    )

    base_instructions = create_instructions()

    emotional_instructions = f"""

CONVERSATION-SPECIFIC EMOTIONAL CONTEXT:

Current feeling: {emotional_context.get("current_feeling", "")}

Current situation: {emotional_context.get("current_situation", "")}

Preferred support: {emotional_context.get("support_preference", "")}

Use this information only when relevant.
Be empathetic and natural.
Never assume an old feeling is still present.
Respect the user's current feelings.
Do not diagnose or label the user.
"""

    chat = client.chats.create(
        model=MODEL,
        history=history,
        config=types.GenerateContentConfig(
            system_instruction=base_instructions + emotional_instructions,
            temperature=0.7,
            max_output_tokens=600
        )
    )

    return chat


# --------------------------------
# UPDATE EMOTIONAL CONTEXT
# --------------------------------

def update_emotional_context(conversation):

    try:

        messages = conversation.get("messages", [])[-12:]

        previous_context = conversation.get(
            "emotional_context",
            get_default_emotional_context()
        )

        prompt = f"""
You manage emotional context for an AI companion.

Read the conversation and update its short-term emotional context.

Previous context:
{json.dumps(previous_context, ensure_ascii=False)}

Recent conversation:
{json.dumps(messages, ensure_ascii=False)}

Return ONLY valid JSON with these exact keys:

{{
    "current_feeling": "",
    "current_situation": "",
    "support_preference": ""
}}

Rules:
1. Only record feelings the user clearly expresses.
2. Do not guess or diagnose emotions.
3. Keep the situation short and useful.
4. Remember the user's support preference.
5. Preserve relevant previous context if it still applies.
6. Update or clear old context if the user says things have changed.
7. Do not store medical details, diagnoses, passwords,
   or other highly sensitive personal information.
8. Keep each value concise.
9. Return empty strings when there is no relevant information.
"""

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.2,
                max_output_tokens=250
            )
        )

        updated_context = json.loads(response.text)

        new_context = {}

        for field in [
            "current_feeling",
            "current_situation",
            "support_preference"
        ]:

            value = updated_context.get(field, "")

            if isinstance(value, str):
                new_context[field] = value[:300]
            else:
                new_context[field] = previous_context.get(field, "")

        new_context["last_updated"] = datetime.now().isoformat()

        conversation["emotional_context"] = new_context

        return True

    except Exception as error:

        print("EMOTIONAL CONTEXT ERROR:", error)

        return False


# --------------------------------
# AUTOMATIC CONVERSATION CATEGORY
# --------------------------------

def generate_category(message):

    try:

        prompt = f"""
Classify this conversation into exactly ONE category.

Categories:
Study & Learning
Projects & Coding
Career & Goals
Personal Life
Creative Ideas
My Thoughts

User's first message:
{message}

Return only the category name.
Do not add explanations.
"""

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=30
            )
        )

        category = response.text.strip()

        allowed_categories = [
            "Study & Learning",
            "Projects & Coding",
            "Career & Goals",
            "Personal Life",
            "Creative Ideas",
            "My Thoughts"
        ]

        if category in allowed_categories:
            return category

        return "My Thoughts"

    except Exception as error:

        print("CATEGORY ERROR:", error)

        return "My Thoughts"


# --------------------------------
# HOME PAGE
# --------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------
# CREATE NEW CONVERSATION
# --------------------------------

@app.route("/new_chat", methods=["POST"])
def new_chat():

    try:

        conversation = create_conversation()

        chat = create_gemini_chat(conversation)

        chat_id = conversation["id"]

        active_chats[chat_id] = chat

        return jsonify({
            "chat_id": chat_id
        })

    except Exception as error:

        print("NEW CHAT ERROR:", error)

        return jsonify({
            "error": "Could not create a new conversation."
        }), 500


# --------------------------------
# CHAT WITH ELORA
# --------------------------------

@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    chat_id = data.get("chat_id")
    message = data.get("message", "")

    if not isinstance(message, str):

        return jsonify({
            "error": "Invalid message."
        }), 400

    message = message.strip()

    if not chat_id or chat_id not in active_chats:

        return jsonify({
            "error": "Please start or reopen a conversation."
        }), 400

    if not message:

        return jsonify({
            "error": "Message cannot be empty."
        }), 400

    try:

        conversation = load_conversation(chat_id)

        if not conversation:

            return jsonify({
                "error": "Conversation not found."
            }), 404

        response = active_chats[chat_id].send_message(message)

        reply = response.text or (
            "I'm having trouble replying right now."
        )

        conversation["messages"].append({
            "role": "user",
            "text": message
        })

        conversation["messages"].append({
            "role": "model",
            "text": reply
        })

        update_emotional_context(conversation)

        save_conversation(conversation)

        # First message: generate title and category
        if len(conversation["messages"]) == 2:

            try:

                title = generate_title(message)

                if title:
                    conversation["title"] = title

                category = generate_category(message)

                conversation["category"] = category

                save_conversation(conversation)

            except Exception as error:

                print("TITLE/CATEGORY ERROR:", error)

        try:

            manage_personal_memory(message)

        except Exception as error:

            print("PERSONAL MEMORY UPDATE ERROR:", error)

        return jsonify({
            "reply": reply
        })

    except Exception as error:

        print("CHAT ERROR:", error)

        return jsonify({
            "error": "Something went wrong. Please try again."
        }), 500


# --------------------------------
# GET ALL CONVERSATIONS
# --------------------------------

@app.route("/conversations", methods=["GET"])
def conversations():

    try:

        all_conversations = get_all_conversations()

        return jsonify(all_conversations)

    except Exception as error:

        print("CONVERSATIONS ERROR:", error)

        return jsonify({
            "error": "Could not load conversations."
        }), 500


# --------------------------------
# OPEN OLD CONVERSATION
# --------------------------------

@app.route("/open_chat", methods=["POST"])
def open_chat():

    data = request.get_json(silent=True) or {}

    chat_id = data.get("chat_id")

    if not chat_id:

        return jsonify({
            "error": "Conversation ID is required."
        }), 400

    try:

        conversation = load_conversation(chat_id)

        if not conversation:

            return jsonify({
                "error": "Conversation not found."
            }), 404

        chat = create_gemini_chat(conversation)

        active_chats[chat_id] = chat

        return jsonify({
            "chat_id": chat_id,
            "messages": conversation["messages"],
            "title": conversation["title"]
        })

    except Exception as error:

        print("OPEN CHAT ERROR:", error)

        return jsonify({
            "error": "Could not reopen this conversation."
        }), 500


# --------------------------------
# DELETE CONVERSATION
# --------------------------------

@app.route("/delete_conversation", methods=["POST"])
def remove_conversation():

    data = request.get_json(silent=True) or {}

    chat_id = data.get("chat_id")

    if not isinstance(chat_id, str) or not chat_id.strip():

        return jsonify({
            "error": "Invalid conversation ID."
        }), 400

    try:

        conversation = load_conversation(chat_id)

        if not conversation:

            return jsonify({
                "error": "Conversation not found."
            }), 404

        delete_conversation(chat_id)

        active_chats.pop(chat_id, None)

        return jsonify({
            "success": True,
            "message": "Conversation deleted successfully."
        })

    except Exception as error:

        print("DELETE CONVERSATION ERROR:", error)

        return jsonify({
            "error": "Could not delete conversation."
        }), 500


# --------------------------------
# GET PERSONAL MEMORY
# --------------------------------

@app.route("/memory", methods=["GET"])
def get_memory():

    try:

        memory_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "personal_memory.json"
        )

        with open(memory_path, "r", encoding="utf-8") as file:
            memory = json.load(file)

        return jsonify(memory)

    except Exception as error:

        print("MEMORY ERROR:", error)

        return jsonify({
            "error": "Could not load memories."
        }), 500


# --------------------------------
# DELETE INDIVIDUAL MEMORY
# --------------------------------

@app.route("/delete_memory", methods=["POST"])
def delete_memory():

    data = request.get_json(silent=True) or {}

    category = data.get("category")
    index = data.get("index")

    allowed_categories = [
        "interests",
        "goals",
        "preferences",
        "important_details"
    ]

    if category not in allowed_categories:

        return jsonify({
            "error": "Invalid memory category."
        }), 400

    if not isinstance(index, int) or isinstance(index, bool):

        return jsonify({
            "error": "Invalid memory index."
        }), 400

    try:

        memory_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "personal_memory.json"
        )

        with open(memory_path, "r", encoding="utf-8") as file:
            memory = json.load(file)

        if category not in memory:

            return jsonify({
                "error": "Memory category not found."
            }), 404

        if index < 0 or index >= len(memory[category]):

            return jsonify({
                "error": "Memory not found."
            }), 404

        removed_memory = memory[category].pop(index)

        with open(memory_path, "w", encoding="utf-8") as file:

            json.dump(
                memory,
                file,
                indent=4,
                ensure_ascii=False
            )

        return jsonify({
            "success": True,
            "removed": removed_memory
        })

    except Exception as error:

        print("DELETE MEMORY ERROR:", error)

        return jsonify({
            "error": "Could not delete memory."
        }), 500


# --------------------------------
# RUN ELORA
# --------------------------------

if __name__ == "__main__":

    app.run(debug=True)
