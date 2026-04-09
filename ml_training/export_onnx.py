"""
Export trained PyTorch model to ONNX format.

Usage:
    python export_onnx.py --model-path checkpoints/best_model.pth
"""

import torch
import json
from pathlib import Path
import argparse
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.ml.model import GestureNet


def export_to_onnx(
    model: torch.nn.Module,
    output_path: str,
    input_shape: tuple = (1, 32, 165),
    opset_version: int = 17
):
    """
    Export PyTorch model to ONNX format.
    
    Args:
        model: Trained PyTorch model
        output_path: Path to save ONNX model
        input_shape: Input tensor shape (batch, timesteps, features)
        opset_version: ONNX opset version
    """
    model.eval()
    
    # Create dummy input
    dummy_input = torch.randn(*input_shape).float()
    
    # Export
    print(f"Exporting to ONNX (opset {opset_version})...")
    torch.onnx.export(
        model,
        dummy_input,
        output_path,
        input_names=["input"],
        output_names=["output"],
        dynamic_axes={
            "input": {0: "batch_size"},
            "output": {0: "batch_size"}
        },
        opset_version=opset_version,
        do_constant_folding=True,
        verbose=False,
    )
    
    print(f"✓ ONNX model saved to {output_path}")


def generate_label_map(num_classes: int = 300, output_path: str = "label_map.json"):
    """
    Generate label map for gesture classes.
    
    Args:
        num_classes: Number of gesture classes
        output_path: Path to save label map
    """
    labels = {
        # Alphabet (0-25)
        **{str(i): chr(65 + i) for i in range(26)},
        # Numbers (26-35)
        **{str(26 + i): str(i) for i in range(10)},
        # Greetings (36-45)
        **{
            "36": "Hello",
            "37": "Thank you",
            "38": "Sorry",
            "39": "Please",
            "40": "Yes",
            "41": "No",
            "42": "Good morning",
            "43": "Good night",
            "44": "How are you",
            "45": "I am fine",
        },
        # Emotions (46-53)
        **{
            "46": "Happy",
            "47": "Sad",
            "48": "Angry",
            "49": "Confused",
            "50": "Excited",
            "51": "Tired",
            "52": "Scared",
            "53": "Bored",
        },
        # Phrases (54-68)
        **{
            "54": "What is your name",
            "55": "Where are you from",
            "56": "Nice to meet you",
            "57": "How old are you",
            "58": "Do you speak ISL",
            "59": "Can you help me",
            "60": "I love you",
            "61": "See you later",
            "62": "Come here",
            "63": "Go there",
            "64": "Well done",
            "65": "Thank you very much",
            "66": "Congratulations",
            "67": "Happy birthday",
            "68": "Merry Christmas",
        },
    }
    
    # Fill remaining classes
    for i in range(69, num_classes):
        labels[str(i)] = f"gesture_{i}"
    
    with open(output_path, "w") as f:
        json.dump(labels, f, indent=2)
    
    print(f"✓ Label map saved to {output_path} ({num_classes} classes)")


def main():
    """Main export script"""
    parser = argparse.ArgumentParser(description="Export GestureNet to ONNX")
    parser.add_argument("--model-path", type=str, default="checkpoints/best_model.pth")
    parser.add_argument("--output", type=str, default="models/gesture_net.onnx")
    parser.add_argument("--opset", type=int, default=17)
    parser.add_argument("--num-classes", type=int, default=300)
    args = parser.parse_args()
    
    print("=" * 60)
    print("ONNX Export")
    print("=" * 60)
    
    # Create output directory
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    
    # Load model
    print(f"\nLoading model from {args.model_path}...")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    model = GestureNet(
        input_dim=165,
        hidden=256,
        num_layers=3,
        num_classes=args.num_classes,
        dropout=0.4,
        heads=8
    )
    
    if Path(args.model_path).exists():
        model.load_state_dict(torch.load(args.model_path, map_location=device))
        print("✓ Model loaded")
    else:
        print("⚠ Model file not found, exporting untrained model")
    
    model.to(device)
    
    # Export to ONNX
    export_to_onnx(
        model,
        args.output,
        input_shape=(1, 32, 165),
        opset_version=args.opset
    )
    
    # Generate label map
    label_map_path = Path(args.output).parent / "label_map.json"
    generate_label_map(args.num_classes, str(label_map_path))
    
    # Verify ONNX model
    print("\nVerifying ONNX model...")
    try:
        import onnx
        model_onnx = onnx.load(args.output)
        onnx.checker.check_model(model_onnx)
        print("✓ ONNX model is valid")
    except ImportError:
        print("⚠ ONNX verification skipped (onnx not installed)")
    except Exception as e:
        print(f"✗ ONNX verification failed: {e}")
    
    print("\n" + "=" * 60)
    print(f"ONNX Model:   {args.output}")
    print(f"Label Map:    {label_map_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
