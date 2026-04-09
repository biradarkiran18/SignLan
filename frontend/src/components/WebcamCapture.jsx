/**
 * WebcamCapture Component
 * 
 * Captures video from webcam, extracts landmarks via MediaPipe Holistic,
 * and sends them to the backend via WebSocket for real-time gesture recognition.
 */

import React, { useRef, useEffect, useState, useCallback } from 'react'
import { Holistic, HAND_CONNECTIONS, POSE_CONNECTIONS } from '@mediapipe/holistic'
import { drawConnectors, drawLandmarks } from '@mediapipe/drawing_utils'

export default function WebcamCapture({ 
  onLandmarks, 
  isStreaming = false,
  drawLandmarks: shouldDrawLandmarks = true 
}) {
  const videoRef = useRef(null)
  const canvasRef = useRef(null)
  const holisticRef = useRef(null)
  const rafRef = useRef(null)
  const [cameraReady, setCameraReady] = useState(false)
  const [error, setError] = useState(null)
  const [fps, setFps] = useState(0)
  const frameCountRef = useRef(0)
  const lastTimeRef = useRef(Date.now())

  // Initialize MediaPipe Holistic
  useEffect(() => {
    const startCamera = async () => {
      try {
        // Get camera stream
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { 
            width: { ideal: 640 },
            height: { ideal: 480 },
            facingMode: 'user'
          },
          audio: false
        })

        if (videoRef.current) {
          videoRef.current.srcObject = stream
          
          // Wait for video to be ready
          videoRef.current.onloadedmetadata = () => {
            videoRef.current.play()
          }
        }

        // Initialize MediaPipe
        const holistic = new Holistic({
          locateFile: (file) => 
            `https://cdn.jsdelivr.net/npm/@mediapipe/holistic/${file}`
        })

        holistic.setOptions({
          modelComplexity: 1,
          smoothLandmarks: true,
          enableSegmentation: false,
          refineFaceLandmarks: true,
          minDetectionConfidence: 0.5,
          minTrackingConfidence: 0.5
        })

        // Set result callback
        holistic.onResults(onResults)
        holisticRef.current = holistic

        setCameraReady(true)
      } catch (err) {
        setError(`Camera error: ${err.message}`)
        console.error('Camera init error:', err)
      }
    }

    startCamera()

    return () => {
      // Cleanup
      if (videoRef.current?.srcObject) {
        videoRef.current.srcObject.getTracks().forEach(track => track.stop())
      }
      if (rafRef.current) {
        cancelAnimationFrame(rafRef.current)
      }
      if (holisticRef.current) {
        holisticRef.current.close()
      }
    }
  }, [])

  // Process frames
  const onResults = useCallback((results) => {
    // Draw on canvas
    if (shouldDrawLandmarks && canvasRef.current && videoRef.current) {
      const canvas = canvasRef.current
      const ctx = canvas.getContext('2d')

      canvas.width = videoRef.current.videoWidth
      canvas.height = videoRef.current.videoHeight

      // Draw flipped video
      ctx.save()
      ctx.scale(-1, 1)
      ctx.translate(-canvas.width, 0)
      ctx.drawImage(videoRef.current, 0, 0)
      ctx.restore()

      // Draw pose connections
      if (results.poseLandmarks) {
        drawConnectors(ctx, results.poseLandmarks, POSE_CONNECTIONS, {
          color: '#00ff00',
          lineWidth: 2
        })
        drawLandmarks(ctx, results.poseLandmarks, {
          color: '#00ff00',
          radius: 4
        })
      }

      // Draw hand connections
      if (results.leftHandLandmarks) {
        drawConnectors(ctx, results.leftHandLandmarks, HAND_CONNECTIONS, {
          color: '#0000ff',
          lineWidth: 2
        })
      }
      if (results.rightHandLandmarks) {
        drawConnectors(ctx, results.rightHandLandmarks, HAND_CONNECTIONS, {
          color: '#ff0000',
          lineWidth: 2
        })
      }
    }

    // Extract and flatten landmarks
    if (isStreaming && results.leftHandLandmarks && results.rightHandLandmarks && results.poseLandmarks) {
      const landmarks = extractLandmarks(results)
      if (landmarks && onLandmarks) {
        onLandmarks(landmarks)
      }
    }

    // Update FPS
    frameCountRef.current++
    const now = Date.now()
    if (now - lastTimeRef.current >= 1000) {
      setFps(frameCountRef.current)
      frameCountRef.current = 0
      lastTimeRef.current = now
    }

    // Continue processing
    if (cameraReady && videoRef.current) {
      rafRef.current = requestAnimationFrame(() => {
        holisticRef.current?.send({ image: videoRef.current })
      })
    }
  }, [isStreaming, onLandmarks, shouldDrawLandmarks, cameraReady])

  // Initial frame processing
  useEffect(() => {
    if (!cameraReady || !holisticRef.current || !videoRef.current) return

    const processFrame = async () => {
      if (videoRef.current.readyState === videoRef.current.HAVE_ENOUGH_DATA) {
        await holisticRef.current.send({ image: videoRef.current })
      }
      rafRef.current = requestAnimationFrame(processFrame)
    }

    rafRef.current = requestAnimationFrame(processFrame)

    return () => {
      if (rafRef.current) cancelAnimationFrame(rafRef.current)
    }
  }, [cameraReady])

  return (
    <div className="relative w-full max-w-2xl mx-auto bg-black rounded-lg overflow-hidden shadow-lg">
      {/* Video element (hidden) */}
      <video
        ref={videoRef}
        style={{ display: 'none' }}
        width={640}
        height={480}
      />

      {/* Canvas for display */}
      <canvas
        ref={canvasRef}
        className="w-full h-auto"
        style={{ transform: 'scaleX(-1)' }}
      />

      {/* Status overlays */}
      <div className="absolute top-4 left-4 bg-black bg-opacity-70 text-white px-3 py-2 rounded text-sm font-mono">
        <div>{fps} FPS</div>
        <div>{cameraReady ? '✓ Ready' : 'Loading...'}</div>
      </div>

      {/* Error message */}
      {error && (
        <div className="absolute bottom-4 left-4 right-4 bg-red-500 bg-opacity-90 text-white px-4 py-2 rounded text-sm">
          {error}
        </div>
      )}

      {/* Status indicator */}
      <div className="absolute bottom-4 right-4 flex items-center gap-2">
        <div className={`w-3 h-3 rounded-full ${isStreaming ? 'bg-green-500 animate-pulse' : 'bg-gray-500'}`} />
        <span className="text-white text-sm font-mono">
          {isStreaming ? 'Streaming' : 'Idle'}
        </span>
      </div>
    </div>
  )
}

/**
 * Extract 165 landmarks from MediaPipe results
 * Order: 21 left hand + 21 right hand + 13 upper body pose (x,y,z per point)
 */
function extractLandmarks(results) {
  const landmarks = []

  // Left hand (21 points × 3 = 63 values)
  if (results.leftHandLandmarks) {
    results.leftHandLandmarks.forEach(lm => {
      landmarks.push(lm.x, lm.y, lm.z)
    })
  }

  // Right hand (21 points × 3 = 63 values)
  if (results.rightHandLandmarks) {
    results.rightHandLandmarks.forEach(lm => {
      landmarks.push(lm.x, lm.y, lm.z)
    })
  }

  // Upper body pose (13 points × 3 = 39 values)
  // Pose landmarks:0-nose, 1-left-eye, 2-right-eye, 3-left-ear, 4-right-ear
  // 5-left-shoulder, 6-right-shoulder, 7-left-elbow, 8-right-elbow
  // 9-left-wrist, 10-right-wrist, 11-left-hip, 12-right-hip
  if (results.poseLandmarks) {
    const poseIndices = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    poseIndices.forEach(idx => {
      if (results.poseLandmarks[idx]) {
        landmarks.push(
          results.poseLandmarks[idx].x,
          results.poseLandmarks[idx].y,
          results.poseLandmarks[idx].z
        )
      }
    })
  }

  // Return 165 landmarks or null if incomplete
  return landmarks.length === 165 ? landmarks : null
}
