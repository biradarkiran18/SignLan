"""
WebSocket client test utility for gesture recognition.

This script demonstrates how to connect to the WebSocket endpoint,
stream landmark data, and receive real-time predictions.

Usage:
    python test_websocket_client.py --url ws://localhost:8000 --token your-jwt-token
"""

import asyncio
import json
import argparse
from datetime import datetime
import numpy as np
from pathlib import Path
import sys

try:
    import websockets
except ImportError:
    print("Error: websockets library not installed")
    print("Install with: pip install websockets")
    sys.exit(1)


class WebSocketClient:
    """Test client for gesture recognition WebSocket"""
    
    def __init__(self, url: str, token: str, session_id: str = "test-session"):
        self.url = url
        self.token = token
        self.session_id = session_id
        self.ws = None
        self.frame_count = 0
        self.predictions = []
    
    async def connect(self):
        """Connect to WebSocket server"""
        full_url = f"{self.url}/ws/interpret/{self.session_id}"
        
        try:
            self.ws = await websockets.connect(full_url)
            print(f"✓ Connected to {full_url}")
            
            # Authenticate
            await self.ws.send(json.dumps({
                "type": "authenticate",
                "token": self.token
            }))
            
            # Receive connection confirmation
            msg = await self.ws.recv()
            data = json.loads(msg)
            print(f"  Server: {data.get('message')}")
            
            return True
        
        except Exception as e:
            print(f"✗ Connection failed: {e}")
            return False
    
    async def send_frame(self, landmarks: list):
        """Send a single frame of landmarks"""
        if not self.ws:
            return False
        
        try:
            await self.ws.send(json.dumps({
                "type": "frame",
                "landmarks": landmarks
            }))
            self.frame_count += 1
            return True
        except Exception as e:
            print(f"✗ Send failed: {e}")
            return False
    
    async def receive_messages(self):
        """Receive messages from server"""
        if not self.ws:
            return
        
        try:
            while True:
                msg = await asyncio.wait_for(self.ws.recv(), timeout=1.0)
                data = json.loads(msg)
                self._handle_message(data)
        except asyncio.TimeoutError:
            # Timeout is normal when waiting for predictions
            pass
        except Exception as e:
            print(f"✗ Receive error: {e}")
    
    def _handle_message(self, data: dict):
        """Handle received message"""
        msg_type = data.get("type")
        
        if msg_type == "buffer_status":
            progress = data.get("progress_percent", 0)
            current = data.get("current", 0)
            capacity = data.get("capacity", 0)
            bar_length = 30
            filled = int(bar_length * progress / 100)
            bar = "█" * filled + "░" * (bar_length - filled)
            print(f"  Buffer: [{bar}] {progress:.1f}% ({current}/{capacity})")
        
        elif msg_type == "prediction":
            gesture = data.get("gesture", "?")
            confidence = data.get("confidence", 0)
            latency = data.get("inference_time_ms", 0)
            top5 = data.get("top5", [])
            
            self.predictions.append({
                "gesture": gesture,
                "confidence": confidence,
                "timestamp": datetime.now().isoformat()
            })
            
            print(f"  ✓ Prediction: {gesture} ({confidence:.2%}) [{latency:.1f}ms]")
            if top5:
                for name, conf in top5[:3]:
                    print(f"      - {name}: {conf:.2%}")
        
        elif msg_type == "stats":
            frames = data.get("frames_processed", 0)
            inferences = data.get("inferences_run", 0)
            latency = data.get("avg_inference_time_ms", 0)
            print(f"  Stats: {frames} frames, {inferences} inferences, {latency:.2f}ms avg")
        
        elif msg_type == "error":
            print(f"  ✗ Server error: {data.get('message')}")
        
        elif msg_type == "connection":
            print(f"  ✓ {data.get('message')}")
    
    async def stream_dummy_data(self, duration_s: float = 5.0, fps: int = 30):
        """Stream dummy landmark data for testing"""
        frame_interval = 1.0 / fps
        start_time = datetime.now()
        
        print(f"\nStreaming dummy data ({duration_s}s @ {fps} FPS)...")
        
        # Start receiver task
        receiver_task = asyncio.create_task(self.receive_messages())
        
        try:
            while (datetime.now() - start_time).total_seconds() < duration_s:
                # Generate dummy landmarks (165 floats between -1 and 1)
                landmarks = np.random.uniform(-1, 1, 165).tolist()
                
                # Send frame
                await self.send_frame(landmarks)
                
                # Display progress
                elapsed = (datetime.now() - start_time).total_seconds()
                if self.frame_count % 10 == 0:
                    print(f"Frame {self.frame_count}: {elapsed:.1f}s elapsed")
                
                # Wait for frame interval
                await asyncio.sleep(frame_interval)
        
        finally:
            receiver_task.cancel()
            try:
                await receiver_task
            except asyncio.CancelledError:
                pass
    
    async def get_stats(self):
        """Request pipeline statistics"""
        if not self.ws:
            return
        
        try:
            await self.ws.send(json.dumps({"type": "stats"}))
            msg = await asyncio.wait_for(self.ws.recv(), timeout=2.0)
            data = json.loads(msg)
            self._handle_message(data)
        except Exception as e:
            print(f"✗ Stats request failed: {e}")
    
    async def close(self):
        """Close connection"""
        if self.ws:
            try:
                await self.ws.send(json.dumps({"type": "end_session"}))
                await self.ws.close()
                print(f"✓ Disconnected. Predictions: {len(self.predictions)}")
            except Exception as e:
                print(f"✗ Close failed: {e}")
    
    def print_summary(self):
        """Print prediction summary"""
        if not self.predictions:
            print("No predictions made")
            return
        
        print("\n" + "="*60)
        print("PREDICTION SUMMARY")
        print("="*60)
        
        unique_gestures = set(p["gesture"] for p in self.predictions)
        gesture_counts = {g: sum(1 for p in self.predictions if p["gesture"] == g) 
                         for g in unique_gestures}
        avg_confidence = np.mean([p["confidence"] for p in self.predictions])
        
        print(f"Total predictions: {len(self.predictions)}")
        print(f"Unique gestures: {len(unique_gestures)}")
        print(f"Average confidence: {avg_confidence:.2%}")
        print(f"\nMost common gestures:")
        
        for gesture, count in sorted(gesture_counts.items(), 
                                     key=lambda x: x[1], 
                                     reverse=True)[:5]:
            print(f"  {gesture}: {count} times")


async def main():
    parser = argparse.ArgumentParser(description="WebSocket gesture recognition client test")
    parser.add_argument("--url", type=str, default="ws://localhost:8000",
                       help="WebSocket server URL (default: ws://localhost:8000)")
    parser.add_argument("--token", type=str, default="test-token",
                       help="JWT authentication token (default: test-token)")
    parser.add_argument("--session", type=str, default="test-session",
                       help="Session ID (default: test-session)")
    parser.add_argument("--duration", type=float, default=5.0,
                       help="Test duration in seconds (default: 5.0)")
    parser.add_argument("--fps", type=int, default=30,
                       help="Frame rate in FPS (default: 30)")
    
    args = parser.parse_args()
    
    # Create client
    client = WebSocketClient(args.url, args.token, args.session)
    
    # Connect
    if not await client.connect():
        return
    
    # Stream dummy data
    await client.stream_dummy_data(args.duration, args.fps)
    
    # Get final stats
    print("\nRequesting final stats...")
    await client.get_stats()
    
    # Close connection
    await client.close()
    
    # Print summary
    client.print_summary()


if __name__ == "__main__":
    print("="*60)
    print("WebSocket Client Test")
    print("="*60)
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n✓ Test interrupted by user")
