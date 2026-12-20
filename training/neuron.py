
import torch

# Input
x = torch.tensor([5.0])

# Weight
weight = torch.tensor([2.0])

# Bias
bias = torch.tensor([1.0])

# Neuron calculation
output = (x * weight) + bias

print("Input:", x.item())
print("Weight:", weight.item())
print("Bias:", bias.item())
print("Neuron Output:", output.item())
