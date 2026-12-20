
import torch

# Training text
text = "hello"

# Create vocabulary
characters = sorted(set(text))

# Create character-to-ID mapping
char_to_id = {
    char: index
    for index, char in enumerate(characters)
}

# Convert text into token IDs
tokens = [char_to_id[char] for char in text]

# Create input and target sequences
input_tokens = tokens[:-1]
target_tokens = tokens[1:]

# Convert into PyTorch tensors
x = torch.tensor(input_tokens)
y = torch.tensor(target_tokens)

# Display results
print("Original Text:", text)
print("Vocabulary:", characters)

print("\nToken IDs:", tokens)

print("\nInput Tokens:", x)
print("Target Tokens:", y)

print("\nInput Shape:", x.shape)
print("Target Shape:", y.shape)

print("\nELORA Next Token Prediction Data Created Successfully!")
