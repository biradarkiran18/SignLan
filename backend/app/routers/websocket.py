"""
WebSocket endpoint for real-time gesture recognition.

Handles:
- Streaming video frames (as landmark sequences)
- Real-time gesture predictions using ONNX model
- Session management and transcript storage
- Client notifications (predictions, buffer status)
"""

import json
import asyncio
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.base import User, Session, Gesture
from app.schemas.models import UserLogin
from app.ml.pipeline import GesturePipeline
from pathlib import Path

router = APIRouter()

# Global gesture pipeline (initialized on startup)
gesture_pipeline: Optional[GesturePipeline] = None


async def init_gesture_pipeline():
    """Initialize gesture pipeline with trained ONNX model."""
    global gesture_pipeline
    
    # Paths relative to backend directory
    model_path = Path(__file__).parent.parent.parent / "ml_training" / "models" / "gesture_net.onnx"
    label_map_path = Path(__file__).parent.parent.parent / "ml_training" / "models" / "label_map.json"
    
    try:
        gesture_pipeline = GesturePipeline(
            onnx_path=str(model_path),
            label_map_path=str(label_map_path),
            confidence_threshold=0.5,
            num_threads=4
        )
        print(f"✓ Gesture pipeline initialized")
    except Exception as e:
        print(f"✗ Failed to initialize gesture pipeline: {e}")
        gesture_pipeline = None


@router.websocket("/ws/interpret/{session_id}")
async def websocket_interpret(
    websocket: WebSocket,
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    WebSocket endpoint for real-time gesture interpretation.
    
    Protocol:
    CLIENT → SERVER:
    {
        "type": "frame",
        "landmarks": [float; 165]  # 55 points × 3 coords (x, y, z)
    }
    {
        "type": "authenticate",
        "token": "jwt_token"
    }
    
    SERVER → CLIENT:
    {
        "type": "prediction",
        "gesture": str,
        "confidence": float,
        "frame_number": int,
        "top5": [[str, float], ...]
    }
    {
        "type": "buffer_status",
        "current": int,
        "capacity": int,
        "progress_percent": float
    }
    {
        "type": "error",
        "message": str
    }
    {
        "type": "stats",
        "frames_processed": int,
        "inferences_run": int,
        "avg_inference_time_ms": float
    }
    """
    await websocket.accept()
    
    try:
        # Wait for authentication token
        auth_msg = await websocket.receive_text()
        auth_data = json.loads(auth_msg)
        
        if auth_data.get("type") != "authenticate":
            await websocket.send_json({"type": "error", "message": "Expected authentication message"})
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        # Validate token and get user
        token = auth_data.get("token")
        if not token:
            await websocket.send_json({"type": "error", "message": "Token required"})
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        # TODO: Validate JWT token and extract user
        # For now, accept any token (implement full auth in production)
        user_id = "placeholder-user"
        
        # Verify session exists (or create new one)
        stmt = select(Session).filter(Session.id == session_id)
        db_session = await db.execute(stmt)
        db_session = db_session.scalar()
        
        if not db_session:
            # Create new session
            db_session = Session(
                id=session_id,
                user_id=user_id,
                started_at=datetime.utcnow(),
                transcript=[]
            )
            db.add(db_session)
            await db.commit()
        
        # Initialize pipeline if not already done
        if gesture_pipeline is None:
            await init_gesture_pipeline()
        
        if gesture_pipeline is None:
            await websocket.send_json({"type": "error", "message": "Pipeline initialization failed"})
            await websocket.close(code=status.WS_1011_SERVER_ERROR)
            return
        
        # Create fresh pipeline instance for this session
        pipeline = gesture_pipeline
        pipeline.reset()
        
        await websocket.send_json({"type": "connection", "message": "Connected to gesture recognition"})
        
        # Process incoming frames
        predictions_list = []
        
        while True:
            # Receive message with timeout
            try:
                data_str = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
            except asyncio.TimeoutError:
                await websocket.send_json({"type": "error", "message": "Session timeout"})
                break
            
            try:
                data = json.loads(data_str)
            except json.JSONDecodeError:
                await websocket.send_json({"type": "error", "message": "Invalid JSON"})
                continue
            
            msg_type = data.get("type")
            
            # Handle different message types
            if msg_type == "frame":
                landmarks = data.get("landmarks")
                
                if not landmarks or len(landmarks) != 165:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Invalid landmarks (expected 165 floats)"
                    })
                    continue
                
                try:
                    # Process frame
                    prediction = pipeline.push_frame(landmarks)
                    
                    # Send buffer status
                    status_msg = pipeline.peek_buffer_status()
                    await websocket.send_json({
                        "type": "buffer_status",
                        **status_msg
                    })
                    
                    # Send prediction if ready
                    if prediction:
                        # Filter by confidence threshold
                        if prediction['confidence_threshold_met']:
                            predictions_list.append(prediction)
                            
                            await websocket.send_json({
                                "type": "prediction",
                                "gesture": prediction['gesture'],
                                "confidence": round(prediction['confidence'], 4),
                                "frame_number": prediction['frame_number'],
                                "inference_time_ms": prediction['inference_time_ms'],
                                "top5": [
                                    [name, round(conf, 4)]
                                    for name, conf in prediction['top5']
                                ]
                            })
                
                except ValueError as e:
                    await websocket.send_json({"type": "error", "message": str(e)})
            
            elif msg_type == "reset":
                pipeline.reset()
                predictions_list = []
                await websocket.send_json({
                    "type": "info",
                    "message": "Pipeline reset"
                })
            
            elif msg_type == "stats":
                stats = pipeline.get_stats()
                await websocket.send_json({
                    "type": "stats",
                    **stats
                })
            
            elif msg_type == "end_session":
                # Save session and end
                break
            
            else:
                await websocket.send_json({
                    "type": "error",
                    "message": f"Unknown message type: {msg_type}"
                })
    
    except WebSocketDisconnect:
        print(f"Client disconnected from session {session_id}")
    
    except Exception as e:
        print(f"WebSocket error: {e}")
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except:
            pass
    
    finally:
        # Store session transcript in database
        try:
            stmt = select(Session).filter(Session.id == session_id)
            db_session = await db.execute(stmt)
            db_session = db_session.scalar()
            
            if db_session:
                # Update transcript
                db_session.transcript = predictions_list
                db_session.ended_at = datetime.utcnow()
                await db.commit()
                print(f"✓ Session {session_id} saved with {len(predictions_list)} predictions")
        except Exception as e:
            print(f"Failed to save session: {e}")


@router.post("/interpret/session/{session_id}/end")
async def end_interpret_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    End an interpretation session and retrieve results.
    
    Returns:
        Session with predictions transcript
    """
    stmt = select(Session).filter(
        Session.id == session_id,
        Session.user_id == current_user.id
    )
    session = await db.execute(stmt)
    session = session.scalar()
    
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    
    return {
        "session_id": str(session.id),
        "started_at": session.started_at,
        "ended_at": session.ended_at,
        "predictions_count": len(session.transcript) if session.transcript else 0,
        "transcript": session.transcript or []
    }


@router.get("/interpret/session/{session_id}")
async def get_session_detail(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get details of an interpretation session.
    
    Returns:
        Session with full prediction transcript
    """
    stmt = select(Session).filter(
        Session.id == session_id,
        Session.user_id == current_user.id
    )
    session = await db.execute(stmt)
    session = session.scalar()
    
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    
    return {
        "session_id": str(session.id),
        "started_at": session.started_at,
        "ended_at": session.ended_at,
        "predictions": session.transcript or []
    }


@router.get("/interpret/stats")
async def get_pipeline_stats(
    current_user: User = Depends(get_current_user)
):
    """
    Get current gesture pipeline statistics.
    
    Returns:
        Pipeline stats (frames processed, inferences, avg latency)
    """
    if gesture_pipeline is None:
        return {
            "status": "not_initialized",
            "message": "Pipeline not yet initialized"
        }
    
    return {
        "status": "initialized",
        **gesture_pipeline.get_stats()
    }
