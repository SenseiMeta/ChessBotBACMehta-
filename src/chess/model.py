"""
Small policy model: input board tensor (25, 8, 8), output logits over move vocab.
Tiny CNN: Conv -> ReLU -> Conv -> ReLU -> GlobalAvgPool -> Linear to num_moves.
"""
import torch
import torch.nn as nn

from src.chess.representation import NUM_PLANES, BOARD_SIZE


class PolicyCNN(nn.Module):
    def __init__(
        self,
        in_planes: int = NUM_PLANES,
        num_moves: int = 1968,
        ch1: int = 32,
        ch2: int = 64,
    ):
        super().__init__()
        self.conv1 = nn.Conv2d(in_planes, ch1, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(ch1, ch2, kernel_size=3, padding=1)
        self.relu = nn.ReLU(inplace=True)
        self.num_moves = num_moves
        # After two 8x8 convs: 64x8x8 -> global avg -> 64
        self.fc = nn.Linear(ch2, num_moves)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (B, 25, 8, 8) or (B, C, H, W)
        if x.dim() == 3:
            x = x.unsqueeze(0)
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = x.mean(dim=(2, 3))
        return self.fc(x)
