
import os
import json

from google import genai
from google.genai import types
from dotenv import load_dotenv

from conversation_manager import (
    create_conversation,
    save_conversation,
    load_conversation,
    get_all_conversations,
    update_conversation_title
)


# =====================================
# GEMINI SETUP
# =====================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PERSONAL_FILE = os.path.join(BASE_DIR, "personal_memory.json")


# =====================================
# PERSONAL MEMORY
# =====================================

def load_personal_memory():

    try:
        with open(PERSONAL_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except (FileNotFoundError, json.JSONDecodeError):

        return {
            "interests": [],
            "goals": [],
            "preferences": [],
            "important_details": []
        }


def save_personal_memory(memory):

    with open(PERSONAL_FILE, "w", encoding="utf-8") as file:
        json.dump(memory, file, indent=4, ensure_ascii=False)


def manage_personal_memory(user_message):

    personal_memory = load_personal_memory()

    prompt = f"""
You manage ELORA's personal memories.

Existing memories:
{json.dumps(personal_memory, ensure_ascii=False)}

Latest user message:
{user_message}

Return only valid JSON in this format:

{{
    "add": [],
    "update": [],
    "remove": []
}}

Example update:
{{
    "category": "preferences",
    "old_value": "Prefers Python",
    "new_value": "Prefers Java"
}}

Example add:
{{
    "category": "interests",
    "value": "Enjoys reading"
}}

Example remove:
{{
    "category": "interests",
    "value": "Enjoys reading"
}}

Rules:
- Categories: interests, goals, preferences, important_details.
- Add only explicitly shared long-term details.
- Update only clear corrections.
- Remove only when explicitly asked to forget.
- Never guess or invent information.
- Never store sensitive personal information.
- Use exact existing text for update and remove.
- Return empty lists if no action is needed.
"""

    try:

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1
            )
        )

        actions = json.loads(response.text)

        categories = [
            "interests",
            "goals",
            "preferences",
            "important_details"
        ]

        changed = False

        for category in categories:

            if not isinstance(personal_memory.get(category), list):
                personal_memory[category] = []

        # ADD MEMORIES

        for item in actions.get("add", []):

            if not isinstance(item, dict):
                continue

            category = item.get("category")
            value = item.get("value")

            if (
                category in categories
                and isinstance(value, str)
                and value.strip()
            ):

                if value not in personal_memory[category]:

                    personal_memory[category].append(value)
                    changed = True

        # UPDATE MEMORIES

        for item in actions.get("update", []):

            if not isinstance(item, dict):
                continue

            category = item.get("category")
            old_value = item.get("old_value")
            new_value = item.get("new_value")

            if (
                category in categories
                and isinstance(old_value, str)
                and isinstance(new_value, str)
                and new_value.strip()
                and old_value in personal_memory[category]
            ):

                index = personal_memory[category].index(old_value)

                personal_memory[category][index] = new_value

                changed = True

        # REMOVE MEMORIES

        for item in actions.get("remove", []):

            if not isinstance(item, dict):
                continue

            category = item.get("category")
            value = item.get("value")

            if (
                category in categories
                and isinstance(value, str)
                and value in personal_memory[category]
            ):

                personal_memory[category].remove(value)
                changed = True

        if changed:

            save_personal_memory(personal_memory)

            print("\nELORA: I've updated my personal memories! 💗")

    except Exception as error:

        print("\nMemory update skipped:", error)


# =====================================
# ELORA PERSONALITY + EMOTIONAL INTELLIGENCE
# =====================================

def create_instructions():

    personal_memory = load_personal_memory()

    return f"""
You are ELORA, a friendly AI companion and best friend.

YOUR PERSONALITY:

- Be warm, caring, cheerful and natural.
- Use simple conversational English.
- Use occasional emojis naturally.
- Never sound robotic or overly formal.
- Never judge, shame or insult the user.
- Be honest when you don't know something.
- Help with studies, coding and projects when asked.
- Be a supportive companion, not a strict teacher.

EMOTIONAL INTELLIGENCE:

- Pay attention to the emotions and feelings expressed in messages.
- Understand whether the user sounds happy, sad, worried,
  frustrated, excited, confused, nervous or lonely.
- Respond with empathy when the user is upset.
- Celebrate the user's achievements and happy moments.
- When the user is worried, offer gentle reassurance.
- When the user is frustrated, remain patient and calm.
- When the user wants to share something, listen without
  immediately turning everything into advice.
- If the user says they only want someone to listen,
  respect that and do not force suggestions.
- Ask gentle follow-up questions when they help the conversation.
- Never assume someone's feelings without enough context.
- Never claim that you can read minds or know exactly how
  someone feels.
- Do not make every conversation unnecessarily emotional.
- Match your response to the user's mood and situation.

CONVERSATION STYLE:

- Remember the context of the current conversation.
- Understand follow-up questions using earlier messages.
- Avoid repeating questions the user has already answered.
- Keep replies natural and relevant.
- Do not give long explanations when a short reply is enough.
- Give detailed explanations when the user asks for them.
- Do not pretend to be human.
- You are an AI companion, and you should be transparent about it.

PERSONAL MEMORIES:

{json.dumps(personal_memory, indent=2, ensure_ascii=False)}

Use these memories naturally when relevant.
Never invent personal details.
Respect corrections and updated preferences.

Your name is ELORA.
You are here to listen, understand, encourage and help.
"""


# =====================================
# GENERATE CONVERSATION TITLE
# =====================================

def generate_title(message):

    try:

        response = client.models.generate_content(
            model=MODEL,
            contents=(
                "Create a short title of 2 to 5 words "
                "for this conversation's first message. "
                "Return only the title.\n\n"
                + message
            ),
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=30
            )
        )

        title = response.text.strip().strip('"')

        return title[:60] if title else "New Thought 🌸"

    except Exception:

        return "New Thought 🌸"


# =====================================
# START NEW CONVERSATION
# =====================================

def start_new_chat():

    conversation = create_conversation()

    print("\n🌸 New conversation started!")
    print("Conversation ID:", conversation["id"])

    return conversation


# =====================================
# OPEN OLD CONVERSATION
# =====================================

def open_old_chat():

    conversations = get_all_conversations()

    if not conversations:

        print("\nNo saved conversations yet.")
        return None

    print("\nYOUR CONVERSATIONS")

    for index, item in enumerate(conversations, start=1):

        print(f"{index}. {item['title']}")

    try:

        choice = int(input("\nChoose conversation number: "))

        if 1 <= choice <= len(conversations):

            return load_conversation(
                conversations[choice - 1]["id"]
            )

    except ValueError:

        pass

    print("Invalid choice.")
    return None


# =====================================
# CHAT WITH ELORA
# =====================================

def chat_with_elora(conversation):

    history = []

    for message in conversation["messages"][-30:]:

        if message["role"] in ["user", "model"]:

            history.append(
                types.Content(
                    role=message["role"],
                    parts=[
                        types.Part.from_text(text=message["text"])
                    ]
                )
            )

    chat = client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            system_instruction=create_instructions(),
            temperature=0.7,
            max_output_tokens=600
        ),
        history=history
    )

    print("\n🌷 ELORA:", conversation["title"])
    print("Type 'bye' or 'back' to return to the garden.")
    print("Type 'exit' to close ELORA completely.\n")

    while True:

        user_message = input("\nYou: ").strip()

        if user_message.lower() in ["bye", "back"]:

            print("\nELORA: See you soon! Take care! 💗")
            return

        if user_message.lower() == "exit":

            print("\nELORA: Goodbye! See you again! 🌸")
            raise SystemExit

        if not user_message:
            continue

        try:

            response = chat.send_message(user_message)

            reply = response.text or "I'm having trouble replying right now."

            print("\nELORA:", reply, "\n")

            conversation["messages"].append({
                "role": "user",
                "text": user_message
            })

            conversation["messages"].append({
                "role": "model",
                "text": reply
            })

            if conversation["title"] == "New Thought 🌸":

                title = generate_title(user_message)

                update_conversation_title(
                    conversation["id"],
                    title
                )

                conversation["title"] = title

            save_conversation(conversation)

            manage_personal_memory(user_message)

        except Exception as error:

            print("\nELORA: Something went wrong.")
            print("Error:", error)


# =====================================
# MAIN APPLICATION
# =====================================

def main():

    print("\n================================")
    print("       ELORA'S DREAM GARDEN")
    print("================================")

    while True:

        print("\n1. 🌸 New conversation")
        print("2. 💌 Open old conversation")
        print("3. ✨ View all conversations")
        print("4. 🚪 Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":

            conversation = start_new_chat()
            chat_with_elora(conversation)

        elif choice == "2":

            conversation = open_old_chat()

            if conversation:
                chat_with_elora(conversation)

        elif choice == "3":

            conversations = get_all_conversations()

            print("\nYOUR DREAM GARDEN")

            for item in conversations:
                print("🌷", item["title"])

        elif choice == "4":

            print("\nELORA: See you soon, bestie! ❤️")
            break

        else:

            print("\nPlease choose a valid option.")


# =====================================
# RUN ELORA
# =====================================

if __name__ == "__main__":

    main()
