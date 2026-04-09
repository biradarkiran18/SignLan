/**
 * InterpretSession Component
 * 
 * Main page for real-time gesture recognition. Manages:
 * - WebSocket connection to backend
 * - Video capture and landmark extraction
 * - Real-time prediction streaming
 * - Session management
 */

import React, { useState, useEffect, useCallback, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import WebcamCapture from './WebcamCapture'
import GestureDisplay from './GestureDisplay'
import BufferStatus from './BufferStatus'
import PredictionHistory from './PredictionHistory'

export default function InterpretSession() {
  const navigate = useNavigate()
  const wsRef = useRef(null)
  const sessionIdRef = useRef(`session-${Date.now()}`)

  // State
  const [isConnected, setIsConnected] = useState(false)
  const [isStreaming, setIsStreaming] = useState(false)
  const [error, setError] = useState(null)
  const [currentPrediction, setCurrentPrediction] = useState(null)
  const [bufferStatus, setBufferStatus] = useState(null)
  const [predictions, setPredictions] = useState([])
  const [stats, setStats] = useState(null)
  const [sessionStartTime, setSessionStartTime] = useState(null)

  // Get JWT token from localStorage
  const getToken = () => localStorage.getItem('auth_token') || 'test-token'

  // Connect to WebSocket
  const connectWebSocket = useCallback(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
    const host = window.location.host
    const wsUrl = `${protocol}://${host}/ws/interpret/${sessionIdRef.current}`

    try {
      wsRef.current = new WebSocket(wsUrl)

      wsRef.current.onopen = () => {
        console.log('✓ WebSocket connected')
        setIsConnected(true)
        setError(null)

        // Authenticate
        wsRef.current.send(JSON.stringify({
          type: 'authenticate',
          token: getToken()
        }))
      }

      wsRef.current.onmessage = handleWebSocketMessage
      wsRef.current.onerror = () => {
        setError('WebSocket connection error')
      }
      wsRef.current.onclose = () => {
        setIsConnected(false)
        setIsStreaming(false)
      }
    } catch (err) {
      setError(`Connection error: ${err.message}`)
    }
  }, [])

  // Handle WebSocket messages
  const handleWebSocketMessage = useCallback((event) => {
    try {
      const data = JSON.parse(event.data)

      switch (data.type) {
        case 'connection':
          console.log('✓ Server:', data.message)
          setSessionStartTime(new Date())
          break

        case 'buffer_status':
          setBufferStatus(data)
          break

        case 'prediction':
          // Add timestamp to prediction
          const predictionWithTime = {
            ...data,
            timestamp: new Date().toISOString()
          }
          setCurrentPrediction(predictionWithTime)
          setPredictions(prev => [...prev, predictionWithTime])
          break

        case 'stats':
          setStats(data)
          break

        case 'error':
          setError(data.message)
          break

        default:
          console.log('Unknown message type:', data.type)
      }
    } catch (err) {
      console.error('Failed to parse WebSocket message:', err)
    }
  }, [])

  // Send landmarks to WebSocket
  const handleFrameLandmarks = useCallback((landmarks) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'frame',
        landmarks: landmarks
      }))
    }
  }, [])

  // Toggle streaming
  const toggleStreaming = () => {
    if (!isConnected) {
      connectWebSocket()
    } else {
      setIsStreaming(!isStreaming)
    }
  }

  // Request stats
  const requestStats = () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'stats' }))
    }
  }

  // Reset session
  const resetSession = () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'reset' }))
    }
    setPredictions([])
    setCurrentPrediction(null)
    setBufferStatus(null)
  }

  // End session and save
  const endSession = async () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'end_session' }))
      wsRef.current.close()
    }

    // Navigate to session review if predictions were made
    if (predictions.length > 0) {
      // Store session data in localStorage for review
      localStorage.setItem('last_session', JSON.stringify({
        sessionId: sessionIdRef.current,
        predictions: predictions,
        duration: sessionStartTime ? (Date.now() - sessionStartTime.getTime()) / 1000 : 0
      }))
      navigate('/sessions/review')
    } else {
      navigate('/dashboard')
    }
  }

  // Initialize connection on mount
  useEffect(() => {
    connectWebSocket()

    return () => {
      if (wsRef.current) {
        wsRef.current.close()
      }
    }
  }, [connectWebSocket])

  // Duration display
  const duration = sessionStartTime ? ((Date.now() - sessionStartTime.getTime()) / 1000).toFixed(0) : 0

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-4xl font-bold text-white mb-2">
              🤖 Live Gesture Recognition
            </h1>
            <div className="flex items-center gap-4 text-sm text-gray-400">
              <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`} />
                <span>{isConnected ? 'Connected' : 'Disconnected'}</span>
              </div>
              <div>Session: {sessionIdRef.current}</div>
              <div>Duration: {duration}s</div>
              <div>Predictions: {predictions.length}</div>
            </div>
          </div>

          {/* Controls */}
          <div className="flex gap-3">
            <button
              onClick={requestStats}
              className="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded-lg transition-colors"
            >
              📊 Stats
            </button>
            <button
              onClick={resetSession}
              className="px-4 py-2 bg-orange-600 hover:bg-orange-500 text-white rounded-lg transition-colors"
            >
              🔄 Reset
            </button>
            <button
              onClick={toggleStreaming}
              className={`px-4 py-2 rounded-lg transition-colors font-semibold ${
                isStreaming
                  ? 'bg-red-600 hover:bg-red-500 text-white'
                  : isConnected
                  ? 'bg-green-600 hover:bg-green-500 text-white'
                  : 'bg-blue-600 hover:bg-blue-500 text-white'
              }`}
            >
              {isStreaming ? '⏹ Stop' : isConnected ? '▶ Start' : '🔌 Connect'}
            </button>
            <button
              onClick={endSession}
              className="px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg transition-colors"
            >
              👋 End Session
            </button>
          </div>
        </div>

        {/* Error message */}
        {error && (
          <div className="mb-6 p-4 bg-red-500/20 border border-red-500/50 text-red-300 rounded-lg">
            ⚠️ {error}
          </div>
        )}

        {/* Main content grid */}
        <div className="grid grid-cols-3 gap-6 mb-6">
          {/* Left column: Webcam */}
          <div className="col-span-2">
            <div className="mb-4">
              <h2 className="text-lg font-semibold text-white mb-2">📹 Webcam Feed</h2>
              <WebcamCapture
                onLandmarks={handleFrameLandmarks}
                isStreaming={isStreaming}
                drawLandmarks={true}
              />
            </div>

            {/* Buffer Status */}
            <BufferStatus status={bufferStatus} isStreaming={isStreaming} />
          </div>

          {/* Right column: Prediction */}
          <div>
            <h2 className="text-lg font-semibold text-white mb-2">✋ Prediction</h2>
            <GestureDisplay
              prediction={currentPrediction}
              confidence_threshold={0.5}
            />
          </div>
        </div>

        {/* Bottom row: History */}
        <div className="grid grid-cols-1 gap-6">
          <div>
            <h2 className="text-lg font-semibold text-white mb-2">📜 History</h2>
            <PredictionHistory predictions={predictions} maxVisible={15} />
          </div>
        </div>

        {/* Stats display */}
        {stats && (
          <div className="mt-6 p-4 bg-slate-800 rounded-lg text-sm text-gray-300 font-mono">
            <div className="font-semibold mb-2">Pipeline Stats:</div>
            <div className="grid grid-cols-4 gap-4">
              <div>Frames: {stats.frames_processed}</div>
              <div>Inferences: {stats.inferences_run}</div>
              <div>Avg Latency: {stats.avg_inference_time_ms?.toFixed(1)}ms</div>
              <div>Threshold: {(stats.confidence_threshold * 100).toFixed(0)}%</div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
