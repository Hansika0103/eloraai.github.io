
import torch

# Create a weight that can learn
weight = torch.tensor(2.0, requires_grad=True)

# Input and expected output
x = torch.tensor(3.0)
target = torch.tensor(10.0)

# Forward pass
prediction = weight * x

# Calculate loss
loss = (prediction - target) ** 2

print("Initial Weight:", weight.item())
print("Prediction:", prediction.item())
print("Loss:", loss.item())

# Backpropagation
loss.backward()

# Display gradient
print("\nGradient:", weight.grad.item())

# Update weight using gradient descent
learning_rate = 0.01

with torch.no_grad():
    weight -= learning_rate * weight.grad

# Display updated weight
print("\nUpdated Weight:", weight.item())

# Calculate new prediction
new_prediction = weight * x
new_loss = (new_prediction - target) ** 2

print("New Prediction:", new_prediction.item())
print("New Loss:", new_loss.item())

print("\nELORA Backpropagation Completed Successfully!")
