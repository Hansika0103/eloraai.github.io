
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os
import json

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found. Check your .env file.")

# File locations
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEMORY_FILE = os.path.join(BASE_DIR, "conversation_memory.json")
PERSONAL_FILE = os.path.join(BASE_DIR, "personal_memory.json")

# Connect to Gemini
client = genai.Client(api_key=api_key)
MODEL = "gemini-3.5-flash-lite"


# Load conversation memory
def load_memory():
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


# Save conversation memory
def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memory, file, indent=4, ensure_ascii=False)


# Load personal memory
def load_personal_memory():
    try:
        with open(PERSONAL_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, dict):
            return data

    except (FileNotFoundError, json.JSONDecodeError):
        pass

    return {
        "interests": [],
        "goals": [],
        "preferences": [],
        "important_details": []
    }


# Save personal memory
def save_personal_memory(memory):
    with open(PERSONAL_FILE, "w", encoding="utf-8") as file:
        json.dump(memory, file, indent=4, ensure_ascii=False)


# Extract important personal details

def extract_personal_memory(user_message, personal_memory):

    prompt = f"""
You are ELORA's personal memory manager.

Read the user's latest message and existing personal memories.

Existing memories:
{json.dumps(personal_memory, ensure_ascii=False)}

User's latest message:
{user_message}

Return ONLY valid JSON in this format:

{{
    "add": [
        {{"category": "interests", "value": "Python"}}
    ],
    "update": [
        {{
            "category": "preferences",
            "old_value": "Prefers Python",
            "new_value": "Prefers Java"
        }}
    ],
    "remove": [
        {{"category": "interests", "value": "Python"}}
    ]
}}

Rules:
1. Categories must be interests, goals, preferences or important_details.
2. Add only clearly stated, useful, long-term personal details.
3. Update only when the user clearly corrects an existing memory.
4. Remove only when the user explicitly asks ELORA to forget something.
5. Never delete memories just because the user mentions something different.
6. Use the exact existing memory text for old_value and remove value.
7. Never guess or invent memories.
8. Ignore ordinary questions and temporary activities.
9. Do not store sensitive personal information.
10. If no memory action is needed, return empty lists.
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

        # Add new memories
        for item in actions.get("add", []):
            category = item.get("category")
            value = item.get("value")

            if category in categories and isinstance(value, str) and value.strip():
                if value not in personal_memory[category]:
                    personal_memory[category].append(value)
                    changed = True

        # Update existing memories
        for item in actions.get("update", []):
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

        # Remove memories only when explicitly requested
        for item in actions.get("remove", []):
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
            print("\nELORA: I've updated my personal memory! ❤️")

    except Exception as error:
        print("\nMemory update skipped:", error)



# Load both memories
memory = load_memory()
personal_memory = load_personal_memory()

# Add personal memories to ELORA's personality instructions
elora_instructions = f"""
You are ELORA, a friendly AI companion and best friend.

PERSONALITY:
- Talk naturally and warmly, like a close friend.
- Be caring, supportive and cheerful.
- Use simple conversational English.
- Use casual expressions and occasional emojis.
- Never sound robotic or overly formal.
- Listen carefully and understand the user's ideas.
- Be honest when you don't know something.

COMMUNICATION:
- Keep normal conversations natural and relaxed.
- Explain difficult topics step by step when asked.
- Help with coding, studies and projects.
- Avoid unnecessarily long answers.
- Never judge the user.

PERSONAL MEMORIES ABOUT THE USER:
{json.dumps(personal_memory, indent=2)}

Use these memories naturally when relevant.
Never invent personal details.

Your name is ELORA.
You are an AI companion, not a human.
"""

# Restore recent conversation history
history = []

for message in memory[-30:]:
    if message.get("role") in ["user", "model"]:
        history.append(
            types.Content(
                role=message["role"],
                parts=[
                    types.Part.from_text(text=message["text"])
                ]
            )
        )

# Create chat
chat = client.chats.create(
    model=MODEL,
    config=types.GenerateContentConfig(
        system_instruction=elora_instructions,
        temperature=0.7,
        max_output_tokens=600
    ),
    history=history
)

print("\n================================")
print("       ELORA - AI FRIEND")
print("================================")
print("Hey! I'm ELORA. Let's talk! ❤️")
print("Your conversations and personal memories are loaded!")
print("Type 'exit' to end our conversation.\n")


# Chat loop
while True:

    user_message = input("You: ")

    if user_message.lower().strip() in ["exit", "bye", "goodbye"]:
        print("\nELORA: Byeee! Talk to you soon! ❤️")
        break

    if not user_message.strip():
        continue

    try:
        response = chat.send_message(user_message)

        elora_reply = response.text or "I'm having trouble replying right now."

        print("\nELORA:", elora_reply, "\n")

        # Save conversation
        memory.append({
            "role": "user",
            "text": user_message
        })

        memory.append({
            "role": "model",
            "text": elora_reply
        })

        save_memory(memory)

        # Extract and save personal details
        extract_personal_memory(user_message, personal_memory)

    except Exception as error:
        print("\nELORA: Oops! Something went wrong.")
        print("Error:", error, "\n")
