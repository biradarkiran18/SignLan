"""
Data preprocessing and augmentation for gesture recognition.
"""

import numpy as np
import torch
from typing import Tuple, List
import cv2


class LandmarkPreprocessor:
    """
    Preprocess and normalize MediaPipe landmarks.
    """
    
    @staticmethod
    def normalize_landmarks(
        landmarks: np.ndarray,
        use_wrist_normalization: bool = True,
        scale_factor: float = 1.0
    ) -> np.ndarray:
        """
        Normalize landmarks using wrist-relative coordinates.
        
        Args:
            landmarks: Array of shape (55, 3) with x, y, z coordinates
            use_wrist_normalization: Whether to use wrist as origin
            scale_factor: Additional scaling factor
        
        Returns:
            Normalized landmarks array (55, 3)
        """
        arr = landmarks.copy().astype(np.float32)
        
        if len(arr.shape) == 1:
            arr = arr.reshape(55, 3)
        
        # Wrist-relative normalization (left wrist is index 0)
        if use_wrist_normalization and len(arr) >= 1:
            wrist = arr[0].copy()
            arr = arr - wrist
        
        # Scale by hand bounding box diagonal
        distances = np.linalg.norm(arr, axis=1)
        max_distance = distances.max() + 1e-6
        arr = arr / max_distance
        
        return arr
    
    @staticmethod
    def flatten_landmarks(landmarks: np.ndarray) -> np.ndarray:
        """
        Flatten landmarks from (55, 3) to (165,).
        
        Args:
            landmarks: Array of shape (55, 3)
        
        Returns:
            Flattened array (165,)
        """
        return landmarks.reshape(-1).astype(np.float32)
    
    @staticmethod
    def unflatten_landmarks(landmarks: np.ndarray) -> np.ndarray:
        """
        Unflatten landmarks from (165,) to (55, 3).
        
        Args:
            landmarks: Array of shape (165,)
        
        Returns:
            Reshaped array (55, 3)
        """
        return landmarks.reshape(55, 3).astype(np.float32)


class DataAugmentation:
    """
    Data augmentation transforms for gesture sequences.
    """
    
    @staticmethod
    def random_rotation(
        landmarks: np.ndarray,
        angle_range: float = 15.0
    ) -> np.ndarray:
        """
        Apply random 3D rotation to landmarks.
        
        Args:
            landmarks: Array of shape (55, 3)
            angle_range: Max rotation angle in degrees
        
        Returns:
            Rotated landmarks array
        """
        angle = np.random.uniform(-angle_range, angle_range)
        rad = np.radians(angle)
        
        # 2D rotation matrix
        cos_a = np.cos(rad)
        sin_a = np.sin(rad)
        
        rotation_matrix = np.array([
            [cos_a, -sin_a, 0],
            [sin_a, cos_a, 0],
            [0, 0, 1]
        ])
        
        arr = landmarks.copy().astype(np.float32)
        if len(arr.shape) == 1:
            arr = arr.reshape(55, 3)
        
        rotated = np.dot(arr, rotation_matrix.T)
        return rotated
    
    @staticmethod
    def horizontal_flip(landmarks: np.ndarray) -> np.ndarray:
        """
        Flip landmarks horizontally (swap left/right hands).
        
        Args:
            landmarks: Array of shape (55, 3)
        
        Returns:
            Flipped landmarks array
        """
        arr = landmarks.copy().astype(np.float32)
        if len(arr.shape) == 1:
            arr = arr.reshape(55, 3)
        
        # Flip x coordinate
        arr[:, 0] = -arr[:, 0]
        
        # Swap left and right hand landmarks (0-20 <-> 21-41)
        arr_left = arr[0:21].copy()
        arr_right = arr[21:42].copy()
        arr[0:21] = arr_right
        arr[21:42] = arr_left
        
        return arr
    
    @staticmethod
    def time_stretch(
        sequence: np.ndarray,
        stretch_factor: float = None
    ) -> np.ndarray:
        """
        Stretch or compress sequence in time dimension.
        
        Args:
            sequence: Array of shape (T, 165)
            stretch_factor: Factor in range [0.8, 1.2]
        
        Returns:
            Time-stretched sequence
        """
        if stretch_factor is None:
            stretch_factor = np.random.uniform(0.8, 1.2)
        
        # Use linear interpolation
        old_indices = np.arange(len(sequence))
        new_indices = np.linspace(0, len(sequence) - 1, int(len(sequence) * stretch_factor))
        
        stretched = np.zeros((int(len(sequence)), sequence.shape[1]))
        for i in range(sequence.shape[1]):
            stretched[:, i] = np.interp(new_indices, old_indices, sequence[:, i])
        
        return stretched[:len(sequence)]  # Pad/truncate to original length
    
    @staticmethod
    def augment_sequence(
        sequence: np.ndarray,
        rotation_prob: float = 0.5,
        flip_prob: float = 0.3,
        time_stretch_prob: float = 0.3
    ) -> np.ndarray:
        """
        Apply random augmentations to a landmark sequence.
        
        Args:
            sequence: Array of shape (32, 165)
            rotation_prob: Probability of rotation
            flip_prob: Probability of horizontal flip
            time_stretch_prob: Probability of time stretch
        
        Returns:
            Augmented sequence (32, 165)
        """
        seq = sequence.copy().astype(np.float32)
        
        # Ensure proper shape
        if seq.shape != (32, 165):
            return seq
        
        # Apply augmentations with probability
        if np.random.random() < rotation_prob:
            for t in range(seq.shape[0]):
                landmarks = LandmarkPreprocessor.unflatten_landmarks(seq[t])
                rotated = DataAugmentation.random_rotation(landmarks)
                seq[t] = LandmarkPreprocessor.flatten_landmarks(rotated)
        
        if np.random.random() < flip_prob:
            for t in range(seq.shape[0]):
                landmarks = LandmarkPreprocessor.unflatten_landmarks(seq[t])
                flipped = DataAugmentation.horizontal_flip(landmarks)
                seq[t] = LandmarkPreprocessor.flatten_landmarks(flipped)
        
        if np.random.random() < time_stretch_prob:
            seq = DataAugmentation.time_stretch(seq)
        
        return seq


def create_dummy_dataset(
    num_samples: int = 1000,
    num_classes: int = 300,
    sequence_length: int = 32,
    landmark_dim: int = 165
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Create a dummy dataset for testing.
    
    Args:
        num_samples: Number of samples
        num_classes: Number of gesture classes
        sequence_length: Sequence length (32 frames)
        landmark_dim: Landmark dimension (165)
    
    Returns:
        Tuple of (X, y) where X is (N, T, 165) and y is (N,)
    """
    X = np.random.randn(num_samples, sequence_length, landmark_dim).astype(np.float32)
    y = np.random.randint(0, num_classes, num_samples).astype(np.int64)
    return X, y


def create_torch_dataloader(
    X: np.ndarray,
    y: np.ndarray,
    batch_size: int = 32,
    shuffle: bool = True,
    augment: bool = False
):
    """
    Create PyTorch DataLoader from numpy arrays.
    
    Args:
        X: Input array (N, T, 165)
        y: Target array (N,)
        batch_size: Batch size
        shuffle: Whether to shuffle
        augment: Whether to apply augmentation
    
    Returns:
        PyTorch DataLoader
    """
    from torch.utils.data import TensorDataset, DataLoader
    
    X_tensor = torch.from_numpy(X).float()
    y_tensor = torch.from_numpy(y).long()
    
    dataset = TensorDataset(X_tensor, y_tensor)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=shuffle)
    
    return dataloader
