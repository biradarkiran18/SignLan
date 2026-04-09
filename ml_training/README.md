# ML Training Pipeline

Complete machine learning training pipeline for GestureNet - a BiLSTM+Attention model for ISL (Indian Sign Language) gesture recognition.

## Architecture

**GestureNet** - 300-class gesture classifier
- **Input**: Video frames → 32-frame sequences × 55 landmarks × 3 coordinates = (batch, 32, 165)
- **Backbone**: BiLSTM (3 layers, 256 hidden, bidirectional) 
- **Attention**: MultiheadAttention (8 heads)
- **Classifier**: 2-layer dense network
- **Output**: (batch, 300) logits for 300 gesture classes

## Training Pipeline

```
data/
├── raw/                   # Raw video or landmark CSV files
└── processed/             # Preprocessed sequences

1. preprocess.py          # Extract/normalize landmarks, data augmentation
   ↓
2. train.py               # Train GestureNet with validation
   ↓
3. evaluate.py            # Compute metrics (accuracy, precision, recall, F1)
   ↓
4. export_onnx.py         # Export to ONNX for production inference
```

## Step 1: Data Preprocessing

Extract landmarks from videos and prepare training data:

```bash
python preprocess.py --input-dir data/raw --output-dir data/processed
```

**LandmarkPreprocessor**:
- Extracts 55 landmarks per frame (MediaPipe Holistic)
- Normalizes using wrist-relative coordinates
- Scales by max pairwise distance

**DataAugmentation**:
- Random rotation (±15°)
- Horizontal flip (left/right hand swap)
- Time stretching (0.8-1.2×)

## Step 2: Train Model

Train GestureNet on preprocessed data:

```bash
python train.py \
  --batch-size 64 \
  --epochs 100 \
  --lr 0.001 \
  --device cuda  # or 'cpu'
```

**Training Configuration**:
- Optimizer: AdamW (lr=1e-3, weight_decay=1e-4)
- Scheduler: CosineAnnealingLR (T_max=100, eta_min=1e-5)
- Loss: CrossEntropyLoss (label_smoothing=0.1)
- Early stopping: patience=15 on validation loss
- Data split: 70% train, 15% val, 15% test

**Outputs**:
- `checkpoints/best_model.pth` - Best model (lowest val loss)
- `checkpoints/history.json` - Training curves

## Step 3: Evaluate Model

Compute evaluation metrics on test set:

```bash
python evaluate.py --model-path checkpoints/best_model.pth --device cuda
```

**Metrics**:
- Top-1 accuracy
- Weighted precision
- Weighted recall
- Weighted F1 score
- Confusion matrix (optional)

**Output**:
- `checkpoints/eval_metrics.json` - Performance metrics

## Step 4: Export to ONNX

Export trained model to ONNX format for production inference:

```bash
python export_onnx.py \
  --model-path checkpoints/best_model.pth \
  --output models/gesture_net.onnx \
  --opset 17
```

**Outputs**:
- `models/gesture_net.onnx` - ONNX model (opset 17, CPU execution provider)
- `models/label_map.json` - Class index → gesture name mapping

## Target Performance

- **Accuracy**: ≥92% top-1 on test set
- **Inference**: <40ms per 32-frame batch (CPU)
- **Classes**: 300 (26 alphabet + 10 numbers + greetings + emotions + phrases)

## Dataset Format

Preprocessed data saved as numpy arrays:
```
X_train.npy  - (N, 32, 165) float32 - landmark sequences
y_train.npy  - (N,) int64 - gesture class indices
```

## Dependencies

```
torch>=2.0.0
numpy
scikit-learn
onnx
onnxruntime
```

## Example Workflow

```bash
# 1. Preprocess data (generates dummy data for testing)
python preprocess.py --num-samples 1000

# 2. Train model (70% train, 15% val, 15% test)
python train.py --batch-size 64 --epochs 100 --lr 0.001

# 3. Evaluate on test set
python evaluate.py --model-path checkpoints/best_model.pth

# 4. Export to ONNX for production
python export_onnx.py --model-path checkpoints/best_model.pth
```

## Production Deployment

Once trained, use exported ONNX model in FastAPI backend:

```python
import onnxruntime as ort
from app.ml.pipeline import GesturePipeline

# Load ONNX model
session = ort.InferenceSession("models/gesture_net.onnx")

# Create inference pipeline
pipeline = GesturePipeline(session, label_map_path="models/label_map.json")

# Predict from 32-frame sequence
predictions = pipeline.predict(frame_sequence)
```

## Troubleshooting

**Out of memory**: Reduce `--batch-size` (default 64 → try 32)
**Slow training**: Enable GPU with `--device cuda`
**Low accuracy**: Increase `--epochs` (default 100 → try 200) or augment data
**ONNX export fails**: Ensure PyTorch model is on CPU before export

## References

- [GestureNet Architecture](../../backend/app/ml/model.py)
- [Preprocessing Utils](preprocess.py)
- [ONNX Format](https://onnx.ai/)
