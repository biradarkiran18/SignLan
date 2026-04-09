"""
Model evaluation script.

Usage:
    python evaluate.py --model-path checkpoints/best_model.pth
"""

import torch
import torch.nn as nn
import numpy as np
from pathlib import Path
import json
import argparse
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.ml.model import GestureNet
from preprocess import create_dummy_dataset, create_torch_dataloader


def evaluate_model(
    model: nn.Module,
    test_loader,
    device: str = "cpu"
):
    """
    Evaluate model on test set.
    
    Args:
        model: Trained model
        test_loader: Test DataLoader
        device: torch device
    
    Returns:
        Dictionary with metrics
    """
    model.eval()
    device = torch.device(device)
    
    all_preds = []
    all_labels = []
    
    with torch.no_grad():
        for X, y in test_loader:
            X = X.to(device)
            y = y.to(device)
            
            logits = model(X)
            _, preds = torch.max(logits, 1)
            
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(y.cpu().numpy())
    
    all_preds = np.array(all_preds)
    all_labels = np.array(all_labels)
    
    # Calculate metrics
    top1_acc = (all_preds == all_labels).mean()
    precision = precision_score(all_labels, all_preds, average='weighted', zero_division=0)
    recall = recall_score(all_labels, all_preds, average='weighted', zero_division=0)
    f1 = f1_score(all_labels, all_preds, average='weighted', zero_division=0)
    
    metrics = {
        "top1_accuracy": float(top1_acc),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "total_samples": len(all_labels),
        "correct": int((all_preds == all_labels).sum()),
    }
    
    return metrics, all_preds, all_labels


def main():
    """Main evaluation script"""
    parser = argparse.ArgumentParser(description="Evaluate GestureNet")
    parser.add_argument("--model-path", type=str, default="checkpoints/best_model.pth")
    parser.add_argument("--device", type=str, default="cpu")
    parser.add_argument("--num-samples", type=int, default=1000)
    args = parser.parse_args()
    
    print("=" * 60)
    print("Model Evaluation")
    print("=" * 60)
    
    device = torch.device(args.device if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")
    
    # Load model
    print(f"\nLoading model from {args.model_path}...")
    model = GestureNet(
        input_dim=165,
        hidden=256,
        num_layers=3,
        num_classes=300,
        dropout=0.4,
        heads=8
    )
    
    if Path(args.model_path).exists():
        model.load_state_dict(torch.load(args.model_path, map_location=device))
        print("✓ Model loaded")
    else:
        print("✗ Model file not found, using untrained model")
    
    # Create test data
    print(f"\nGenerating test data ({args.num_samples} samples)...")
    X, y = create_dummy_dataset(num_samples=args.num_samples)
    test_loader = create_torch_dataloader(X, y, batch_size=32, shuffle=False)
    
    # Evaluate
    print("\nEvaluating...")
    metrics, preds, labels = evaluate_model(model, test_loader, device=str(device))
    
    # Print results
    print("\n" + "=" * 60)
    print("EVALUATION RESULTS")
    print("=" * 60)
    print(f"Top-1 Accuracy: {metrics['top1_accuracy']:.4f}")
    print(f"Precision:      {metrics['precision']:.4f}")
    print(f"Recall:         {metrics['recall']:.4f}")
    print(f"F1 Score:       {metrics['f1_score']:.4f}")
    print(f"Correct:        {metrics['correct']}/{metrics['total_samples']}")
    
    # Save metrics
    with open("checkpoints/eval_metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)
    
    print(f"\n✓ Metrics saved to checkpoints/eval_metrics.json")


if __name__ == "__main__":
    main()
