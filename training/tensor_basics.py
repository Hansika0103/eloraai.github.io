import torch

numbers = torch.tensor([10, 20, 30, 40])

print("Our first tensor:")
print(numbers)

print("Shape:", numbers.shape)
print("Data type:", numbers.dtype)

print("Addition:", numbers + 5)
print("Multiplication:", numbers * 2)

matrix = torch.tensor([
    [1, 2, 3],
    [4, 5, 6]
])

print("Matrix:")
print(matrix)

print("Matrix shape:", matrix.shape)
print("Device:", numbers.device)