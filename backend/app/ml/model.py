import torch
import torch.nn as nn
import torch.nn.functional as F

class GestureNet(nn.Module):
    """
    Bidirectional LSTM with multi-head self-attention readout.
    Input : (B, T=32, F=165)
    Output: (B, num_classes)
    """
    
    def __init__(
        self,
        input_dim: int = 165,
        hidden: int = 256,
        num_layers: int = 3,
        num_classes: int = 300,
        dropout: float = 0.4,
        heads: int = 8,
    ):
        super().__init__()
        self.input_dim = input_dim
        self.hidden = hidden
        self.num_layers = num_layers
        self.num_classes = num_classes
        
        # Projection layer
        self.proj = nn.Linear(input_dim, hidden)
        self.norm = nn.LayerNorm(hidden)
        
        # Bidirectional LSTM
        self.lstm = nn.LSTM(
            hidden,
            hidden,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0,
        )
        
        # Multi-head attention
        self.attn = nn.MultiheadAttention(
            embed_dim=hidden * 2,
            num_heads=heads,
            batch_first=True,
            dropout=0.1,
        )
        
        # Classifier head
        self.classifier = nn.Sequential(
            nn.Linear(hidden * 2, 512),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(512, num_classes),
        )
    
    def forward(self, x):
        """
        Forward pass.
        Args:
            x: (B, T, F) where B=batch, T=32, F=165
        Returns:
            logits: (B, num_classes)
        """
        # Project landmarks to hidden dimension
        x = self.norm(self.proj(x))  # (B, T, hidden)
        
        # LSTM
        out, _ = self.lstm(x)  # (B, T, hidden*2)
        
        # Self-attention
        attn_out, _ = self.attn(out, out, out)  # (B, T, hidden*2)
        
        # Global average pooling
        pooled = attn_out.mean(dim=1)  # (B, hidden*2)
        
        # Classification
        logits = self.classifier(pooled)  # (B, num_classes)
        
        return logits


if __name__ == "__main__":
    # Test model
    model = GestureNet()
    x = torch.randn(4, 32, 165)
    out = model(x)
    print(f"Input shape: {x.shape}")
    print(f"Output shape: {out.shape}")
    print(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")
