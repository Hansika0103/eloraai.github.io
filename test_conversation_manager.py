
from conversation_manager import (
    create_conversation,
    save_conversation,
    load_conversation,
    get_all_conversations,
    update_conversation_title
)

# Create conversation
chat = create_conversation()

print("\n1. CREATED:", chat["title"])

# Add messages
chat["messages"].append({
    "role": "user",
    "text": "Teach me Python from basics"
})

chat["messages"].append({
    "role": "model",
    "text": "Of course! Let's start with variables."
})

# Save conversation
save_conversation(chat)

# Update title
update_conversation_title(
    chat["id"],
    "Python Learning 🐍"
)

# Load updated conversation
loaded_chat = load_conversation(chat["id"])

print("\n2. UPDATED TITLE:", loaded_chat["title"])
print("3. MESSAGES:", loaded_chat["messages"])

# List conversations
all_chats = get_all_conversations()

print("\n4. TOTAL CONVERSATIONS:", len(all_chats))

print("\nTITLE UPDATE TEST COMPLETED! 🌸")
