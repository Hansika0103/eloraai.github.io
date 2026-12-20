
import torch
import torch.nn as nn

torch.manual_seed(42)

# Input data
X = torch.tensor([
    [0.0, 0.0],
    [0.0, 1.0],
    [1.0, 0.0],
    [1.0, 1.0]
])

# Expected outputs
Y = torch.tensor([
    [0.0],
    [1.0],
    [1.0],
    [0.0]
])

# Create neural network
model = nn.Sequential(
    nn.Linear(2, 8),
    nn.ReLU(),
    nn.Linear(8, 1)
)

# Loss function and optimizer
loss_function = nn.BCEWithLogitsLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.05)

# Training
for epoch in range(2000):

    # Forward propagation
    predictions = model(X)

    # Calculate loss
    loss = loss_function(predictions, Y)

    # Backpropagation
    optimizer.zero_grad()
    loss.backward()

    # Update weights
    optimizer.step()

    if (epoch + 1) % 500 == 0:
        print("Epoch:", epoch + 1, "Loss:", loss.item())

# Test the network
with torch.no_grad():
    results = torch.sigmoid(model(X))

print("\nFinal Predictions:")

for i in range(len(X)):
    print(
        X[i].tolist(),
        "->",
        round(results[i].item(), 3)
    )
