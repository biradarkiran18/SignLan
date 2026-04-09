"""
Real-time gesture recognition pipeline using ONNX model inference.

Performs:
- Frame buffering (32-frame sliding window)
- Landmark normalization (wrist-relative, bounding-box scaling)
- ONNX model inference
- Confidence filtering and top-K predictions
"""

import numpy as np
from collections import deque
from typing import Optional, Dict, List, Tuple
import onnxruntime as ort
from scipy.special import softmax
import json
from pathlib import Path
import time


class GesturePipeline:
    """
    Real-time gesture recognition pipeline.
    
    Processes video frames as landmark sequences and outputs gesture predictions
    with confidence scores. Uses ONNX Runtime for efficient CPU inference.
    """
    
    def __init__(
        self,
        onnx_path: str,
        label_map_path: str,
        confidence_threshold: float = 0.3,
        num_threads: int = 4
    ):
        """
        Initialize the inference pipeline.
        
        Args:
            onnx_path: Path to trained ONNX model
            label_map_path: Path to label_map.json (class index → gesture name)
            confidence_threshold: Minimum confidence to report prediction (0-1)
            num_threads: Number of CPU threads for ONNX Runtime
        """
        # Initialize ONNX Runtime
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = num_threads
        opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        
        try:
            self.session = ort.InferenceSession(
                str(onnx_path),
                sess_options=opts,
                providers=['CPUExecutionProvider']
            )
        except Exception as e:
            raise RuntimeError(f"Failed to load ONNX model: {e}")
        
        # Load label map
        try:
            with open(label_map_path, 'r') as f:
                label_json = json.load(f)
                self.label_map = {int(k): v for k, v in label_json.items()}
        except Exception as e:
            raise RuntimeError(f"Failed to load label map: {e}")
        
        # Configuration
        self.confidence_threshold = confidence_threshold
        self.buffer_size = 32
        
        # Frame buffer (ring buffer)
        self.buffer: deque = deque(maxlen=self.buffer_size)
        
        # Metrics
        self.frames_processed = 0
        self.inferences_run = 0
        self.total_inference_time = 0.0
    
    def push_frame(self, landmarks: List[float]) -> Optional[Dict]:
        """
        Process a single frame of landmarks.
        
        When buffer reaches 32 frames, runs inference and returns prediction.
        Prediction is emitted every frame after buffer full (sliding window).
        
        Args:
            landmarks: List of 165 floats (55 landmarks × 3 coordinates each)
                      From MediaPipe Holistic:
                      - Indices 0-20: Left hand (21 points)
                      - Indices 21-41: Right hand (21 points)  
                      - Indices 42-54: Upper body pose (13 points)
        
        Returns:
            Prediction dict if buffer full, else None:
            {
                'gesture': str - Predicted gesture name
                'confidence': float - Confidence score (0-1)
                'frame_number': int - Current frame index in sequence
                'top5': List[Tuple[str, float]] - Top 5 predictions
                'inference_time_ms': float - Time to run inference
            }
        """
        # Validate input
        if len(landmarks) != 165:
            raise ValueError(f"Expected 165 landmarks, got {len(landmarks)}")
        
        # Normalize and add to buffer
        normalized = self._normalize_landmarks(landmarks)
        self.buffer.append(normalized)
        self.frames_processed += 1
        
        # Not ready for inference yet
        if len(self.buffer) < self.buffer_size:
            return None
        
        # Run inference on full buffer
        prediction = self._infer()
        
        return prediction
    
    def peek_buffer_status(self) -> Dict[str, int]:
        """
        Get current buffer fill status.
        
        Returns:
            {'current': int, 'capacity': int, 'progress_percent': float}
        """
        current = len(self.buffer)
        return {
            'current': current,
            'capacity': self.buffer_size,
            'progress_percent': round(100 * current / self.buffer_size, 1)
        }
    
    def reset(self):
        """Reset frame buffer."""
        self.buffer.clear()
    
    def get_stats(self) -> Dict:
        """
        Get pipeline statistics.
        
        Returns:
            Dictionary with processed frames, inference count, avg latency
        """
        avg_time = (
            self.total_inference_time / self.inferences_run
            if self.inferences_run > 0
            else 0.0
        )
        return {
            'frames_processed': self.frames_processed,
            'inferences_run': self.inferences_run,
            'avg_inference_time_ms': round(avg_time, 2),
            'buffer_size': self.buffer_size,
            'confidence_threshold': self.confidence_threshold,
        }
    
    def _infer(self) -> Dict:
        """
        Run model inference on current buffer.
        
        Returns:
            Prediction dictionary with gesture, confidence, top-5
        """
        # Prepare tensor: (1, 32, 165)
        seq = np.array(list(self.buffer), dtype=np.float32)[np.newaxis]
        
        # Run ONNX inference
        start_time = time.time()
        try:
            output = self.session.run(None, {'input': seq})
            logits = output[0]  # (1, 300)
        except Exception as e:
            raise RuntimeError(f"ONNX inference failed: {e}")
        
        inference_time = (time.time() - start_time) * 1000  # milliseconds
        
        # Compute probabilities
        probs = softmax(logits[0])  # (300,)
        top_idx = int(probs.argmax())
        top_conf = float(probs[top_idx])
        
        # Get top-5 predictions
        top5_indices = probs.argsort()[-5:][::-1]
        top5 = [
            (self.label_map.get(int(idx), f'gesture_{int(idx)}'), float(probs[idx]))
            for idx in top5_indices
        ]
        
        # Update metrics
        self.inferences_run += 1
        self.total_inference_time += inference_time
        
        return {
            'gesture': self.label_map.get(top_idx, f'gesture_{top_idx}'),
            'confidence': top_conf,
            'confidence_threshold_met': top_conf >= self.confidence_threshold,
            'frame_number': self.frames_processed,
            'top5': top5,
            'inference_time_ms': round(inference_time, 2),
        }
    
    def _normalize_landmarks(self, landmarks: List[float]) -> np.ndarray:
        """
        Normalize landmarks using wrist-relative coordinates and bounding-box scaling.
        
        Normalization steps:
        1. Subtract wrist position (landmark index 0 - left wrist)
           → Makes gesture position-invariant
        2. Scale by max pairwise distance in bounding box
           → Makes gesture scale-invariant
        
        Args:
            landmarks: List of 165 floats (55 points × 3 coords)
        
        Returns:
            Normalized landmarks as float32 array (165,)
        """
        arr = np.array(landmarks, dtype=np.float32).reshape(55, 3)  # (55, 3)
        
        # Use left wrist (first point) as origin for position invariance
        wrist = arr[0]
        arr = arr - wrist
        
        # Scale by hand bounding box diagonal for scale invariance
        distances = np.linalg.norm(arr, axis=1)
        scale = distances.max() + 1e-6
        arr = arr / scale
        
        return arr.flatten().astype(np.float32)  # (165,)


if __name__ == "__main__":
    # Test pipeline initialization
    print("GesturePipeline class definition complete")
    print("To use, initialize with ONNX model path and label map")
