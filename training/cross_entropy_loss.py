
import torch
import torch.nn as nn

# Create Cross Entropy Loss function
loss_function = nn.CrossEntropyLoss()

# Predicted scores (logits)
predictions = torch.tensor([
    [0.1, 2.0, 0.5, 0.3],
    [2.5, 0.2, 0.1, 0.4],
    [0.2, 0.3, 2.2, 0.1]
])

# Correct answers (class IDs)
targets = torch.tensor([1, 0, 2])

# Calculate loss
loss = loss_function(predictions, targets)

print("Predicted Logits:")
print(predictions)

print("\nCorrect Targets:")
print(targets)

print("\nCross Entropy Loss:")
print(loss.item())

# Test a better prediction

better_predictions = torch.tensor([
    [0.1, 3.0, 0.2, 0.1],
    [3.0, 0.1, 0.2, 0.1],
    [0.1, 0.2, 3.0, 0.1]
])

better_loss = loss_function(
    better_predictions,
    targets
)

print("\nBetter Prediction Loss:")
print(better_loss.item())


print("\nELORA Cross Entropy Loss Completed Successfully!")
