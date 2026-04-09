"""
Training script for GestureNet model.

Usage:
    python train.py --batch-size 64 --epochs 100 --lr 0.001
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.optim.lr_scheduler import CosineAnnealingLR
from torch.utils.data import random_split
import numpy as np
from pathlib import Path
import json
import argparse
from tqdm import tqdm

# Import from backend
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.ml.model import GestureNet
from preprocess import create_dummy_dataset, create_torch_dataloader, DataAugmentation


class GestureTrainer:
    """
    Training loop for GestureNet model.
    """
    
    def __init__(
        self,
        model: nn.Module,
        train_loader,
        val_loader,
        test_loader,
        device: str = "cpu",
        learning_rate: float = 1e-3,
        weight_decay: float = 1e-4,
    ):
        """
        Initialize trainer.
        
        Args:
            model: GestureNet model
            train_loader: Training DataLoader
            val_loader: Validation DataLoader
            test_loader: Test DataLoader
            device: torch device
            learning_rate: Initial learning rate
            weight_decay: L2 regularization
        """
        self.model = model.to(device)
        self.device = device
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.test_loader = test_loader
        
        # Optimizer
        self.optimizer = optim.AdamW(
            model.parameters(),
            lr=learning_rate,
            weight_decay=weight_decay
        )
        
        # Scheduler
        self.scheduler = CosineAnnealingLR(
            self.optimizer,
            T_max=100,
            eta_min=1e-5
        )
        
        # Loss
        self.criterion = nn.CrossEntropyLoss(label_smoothing=0.1)
        
        # Metrics
        self.history = {
            "train_loss": [],
            "train_acc": [],
            "val_loss": [],
            "val_acc": [],
        }
    
    def train_epoch(self):
        """Train for one epoch"""
        self.model.train()
        total_loss = 0.0
        total_correct = 0
        total_samples = 0
        
        for X, y in tqdm(self.train_loader, desc="Training"):
            X = X.to(self.device)
            y = y.to(self.device)
            
            # Forward
            logits = self.model(X)
            loss = self.criterion(logits, y)
            
            # Backward
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
            
            # Metrics
            total_loss += loss.item() * X.size(0)
            _, preds = torch.max(logits, 1)
            total_correct += (preds == y).sum().item()
            total_samples += X.size(0)
        
        avg_loss = total_loss / total_samples
        avg_acc = total_correct / total_samples
        
        return avg_loss, avg_acc
    
    def validate(self):
        """Validate on validation set"""
        self.model.eval()
        total_loss = 0.0
        total_correct = 0
        total_samples = 0
        
        with torch.no_grad():
            for X, y in tqdm(self.val_loader, desc="Validating"):
                X = X.to(self.device)
                y = y.to(self.device)
                
                logits = self.model(X)
                loss = self.criterion(logits, y)
                
                total_loss += loss.item() * X.size(0)
                _, preds = torch.max(logits, 1)
                total_correct += (preds == y).sum().item()
                total_samples += X.size(0)
        
        avg_loss = total_loss / total_samples
        avg_acc = total_correct / total_samples
        
        return avg_loss, avg_acc
    
    def test(self):
        """Test on test set"""
        self.model.eval()
        total_correct = 0
        total_samples = 0
        
        with torch.no_grad():
            for X, y in tqdm(self.test_loader, desc="Testing"):
                X = X.to(self.device)
                y = y.to(self.device)
                
                logits = self.model(X)
                _, preds = torch.max(logits, 1)
                total_correct += (preds == y).sum().item()
                total_samples += X.size(0)
        
        return total_correct / total_samples
    
    def fit(self, epochs: int, patience: int = 15):
        """
        Train model.
        
        Args:
            epochs: Number of epochs
            patience: Early stopping patience
        """
        best_val_loss = float('inf')
        patience_counter = 0
        
        for epoch in range(epochs):
            print(f"\n=== Epoch {epoch + 1}/{epochs} ===")
            
            # Train
            train_loss, train_acc = self.train_epoch()
            self.history["train_loss"].append(train_loss)
            self.history["train_acc"].append(train_acc)
            print(f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.4f}")
            
            # Validate
            val_loss, val_acc = self.validate()
            self.history["val_loss"].append(val_loss)
            self.history["val_acc"].append(val_acc)
            print(f"Val Loss:   {val_loss:.4f} | Val Acc:   {val_acc:.4f}")
            
            # Scheduler
            self.scheduler.step()
            
            # Early stopping
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
                # Save best model
                torch.save(self.model.state_dict(), "checkpoints/best_model.pth")
                print("✓ Model saved")
            else:
                patience_counter += 1
                if patience_counter >= patience:
                    print(f"Early stopping at epoch {epoch + 1}")
                    break
        
        # Test
        print("\n=== Testing ===")
        test_acc = self.test()
        print(f"Test Accuracy: {test_acc:.4f}")
        
        return self.history


def main():
    """Main training script"""
    parser = argparse.ArgumentParser(description="Train GestureNet")
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--device", type=str, default="cpu")
    parser.add_argument("--num-samples", type=int, default=1000)
    parser.add_argument("--num-classes", type=int, default=300)
    args = parser.parse_args()
    
    print("=" * 60)
    print("GestureNet Training")
    print("=" * 60)
    
    # Device
    device = torch.device(args.device if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")
    
    # Create checkpoints directory
    Path("checkpoints").mkdir(exist_ok=True)
    
    # Load data
    print(f"\nLoading dataset ({args.num_samples} samples)...")
    X, y = create_dummy_dataset(
        num_samples=args.num_samples,
        num_classes=args.num_classes
    )
    
    # Split
    train_size = int(0.7 * len(X))
    val_size = int(0.15 * len(X))
    test_size = len(X) - train_size - val_size
    
    indices = np.arange(len(X))
    np.random.shuffle(indices)
    
    train_indices = indices[:train_size]
    val_indices = indices[train_size:train_size + val_size]
    test_indices = indices[train_size + val_size:]
    
    X_train, y_train = X[train_indices], y[train_indices]
    X_val, y_val = X[val_indices], y[val_indices]
    X_test, y_test = X[test_indices], y[test_indices]
    
    print(f"Train: {len(X_train)} | Val: {len(X_val)} | Test: {len(X_test)}")
    
    # DataLoaders
    train_loader = create_torch_dataloader(X_train, y_train, args.batch_size, shuffle=True)
    val_loader = create_torch_dataloader(X_val, y_val, args.batch_size, shuffle=False)
    test_loader = create_torch_dataloader(X_test, y_test, args.batch_size, shuffle=False)
    
    # Model
    print("\nInitializing model...")
    model = GestureNet(
        input_dim=165,
        hidden=256,
        num_layers=3,
        num_classes=args.num_classes,
        dropout=0.4,
        heads=8
    )
    print(f"Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Trainer
    trainer = GestureTrainer(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        test_loader=test_loader,
        device=str(device),
        learning_rate=args.lr,
    )
    
    # Train
    print("\nStarting training...")
    history = trainer.fit(epochs=args.epochs)
    
    # Save history
    with open("checkpoints/history.json", "w") as f:
        json.dump(history, f, indent=2)
    
    print("\n✓ Training complete!")
    print(f"✓ History saved to checkpoints/history.json")


if __name__ == "__main__":
    main()
