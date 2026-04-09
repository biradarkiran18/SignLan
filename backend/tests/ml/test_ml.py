import pytest
import numpy as np

def test_gesture_pipeline_import():
    """Test that GesturePipeline can be imported"""
    from app.ml.pipeline import GesturePipeline
    assert GesturePipeline is not None

def test_gesture_net_model():
    """Test that GestureNet model can be instantiated"""
    import torch
    from app.ml.model import GestureNet
    
    model = GestureNet()
    x = torch.randn(2, 32, 165)
    output = model(x)
    
    assert output.shape == (2, 300)  # batch_size=2, num_classes=300

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
