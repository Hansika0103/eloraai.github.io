
import torch

# Training data
x = torch.tensor([[1.0], [2.0], [3.0], [4.0]])
y = torch.tensor([[3.0], [5.0], [7.0], [9.0]])

# Create learnable weight and bias
weight = torch.randn(1, requires_grad=True)
bias = torch.randn(1, requires_grad=True)

# Learning rate
learning_rate = 0.01

# Train the neuron
for epoch in range(1000):

    # Prediction
    prediction = x * weight + bias

    # Calculate error
    loss = torch.mean((prediction - y) ** 2)

    # Calculate gradients
    loss.backward()

    # Update weight and bias
    with torch.no_grad():
        weight -= learning_rate * weight.grad
        bias -= learning_rate * bias.grad

        weight.grad.zero_()
        bias.grad.zero_()

    if (epoch + 1) % 200 == 0:
        print("Epoch:", epoch + 1, "Loss:", loss.item())

print("\nLearned Weight:", weight.item())
print("Learned Bias:", bias.item())
