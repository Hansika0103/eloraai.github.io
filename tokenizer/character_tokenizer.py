
# ELORA - Character Level Tokenizer

# Training text
text = "hello elora"

# Step 1: Create vocabulary
characters = sorted(set(text))

print("Vocabulary:", characters)

# Step 2: Assign numerical IDs
char_to_id = {
    char: index
    for index, char in enumerate(characters)
}

# Reverse mapping
id_to_char = {
    index: char
    for char, index in char_to_id.items()
}

print("\nCharacter to ID:")
print(char_to_id)

# Step 3: Encode text
def encode(sentence):
    return [char_to_id[char] for char in sentence]

# Step 4: Decode numbers
def decode(numbers):
    return "".join(id_to_char[num] for num in numbers)

sentence = "hello"

encoded = encode(sentence)
decoded = decode(encoded)

print("\nOriginal text:", sentence)
print("Encoded text:", encoded)
print("Decoded text:", decoded)
