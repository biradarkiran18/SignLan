/**
 * SessionReview Component
 * 
 * Shows a review of a completed gesture recognition session with
 * statistics, transcript replay, and gesture breakdown.
 */

import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import PredictionHistory from './PredictionHistory'

export default function SessionReview() {
  const navigate = useNavigate()
  const [session, setSession] = useState(null)
  const [stats, setStats] = useState(null)
  const [selectedGesture, setSelectedGesture] = useState(null)

  useEffect(() => {
    // Load session from localStorage
    const lastSession = localStorage.getItem('last_session')
    if (lastSession) {
      const data = JSON.parse(lastSession)
      setSession(data)
      calculateStats(data.predictions)
    } else {
      navigate('/dashboard')
    }
  }, [navigate])

  const calculateStats = (predictions) => {
    if (!predictions || predictions.length === 0) return

    const gestureMap = {}
    let totalConfidence = 0
    let maxConfidence = 0
    let minConfidence = 1

    predictions.forEach(pred => {
      // Count gestures
      const gesture = pred.gesture
      gestureMap[gesture] = (gestureMap[gesture] || 0) + 1

      // Confidence stats
      const conf = pred.confidence
      totalConfidence += conf
      maxConfidence = Math.max(maxConfidence, conf)
      minConfidence = Math.min(minConfidence, conf)
    })

    const gestures = Object.entries(gestureMap)
      .map(([name, count]) => ({ name, count }))
      .sort((a, b) => b.count - a.count)

    setStats({
      totalPredictions: predictions.length,
      uniqueGestures: Object.keys(gestureMap).length,
      avgConfidence: (totalConfidence / predictions.length * 100).toFixed(1),
      maxConfidence: (maxConfidence * 100).toFixed(1),
      minConfidence: (minConfidence * 100).toFixed(1),
      gestures: gestures,
      displayedPredictions: predictions.slice(-50) // Last 50 for display
    })
  }

  if (!session || !stats) {
    return <div className="text-white">Loading...</div>
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-4xl font-bold text-white mb-2">📝 Session Review</h1>
            <div className="text-sm text-gray-400">
              Session ID: {session.sessionId}
            </div>
          </div>

          <button
            onClick={() => navigate('/dashboard')}
            className="px-6 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg transition-colors"
          >
            Back to Dashboard
          </button>
        </div>

        {/* Statistics Grid */}
        <div className="grid grid-cols-5 gap-4 mb-8">
          <motion.div
            className="bg-gradient-to-br from-blue-900/50 to-blue-800/50 rounded-lg p-6 border border-blue-500/50"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0 }}
          >
            <div className="text-gray-400 text-sm">Total Predictions</div>
            <div className="text-4xl font-bold text-blue-300 mt-2">
              {stats.totalPredictions}
            </div>
          </motion.div>

          <motion.div
            className="bg-gradient-to-br from-green-900/50 to-green-800/50 rounded-lg p-6 border border-green-500/50"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <div className="text-gray-400 text-sm">Unique Gestures</div>
            <div className="text-4xl font-bold text-green-300 mt-2">
              {stats.uniqueGestures}
            </div>
          </motion.div>

          <motion.div
            className="bg-gradient-to-br from-yellow-900/50 to-yellow-800/50 rounded-lg p-6 border border-yellow-500/50"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <div className="text-gray-400 text-sm">Avg Confidence</div>
            <div className="text-4xl font-bold text-yellow-300 mt-2">
              {stats.avgConfidence}%
            </div>
          </motion.div>

          <motion.div
            className="bg-gradient-to-br from-purple-900/50 to-purple-800/50 rounded-lg p-6 border border-purple-500/50"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <div className="text-gray-400 text-sm">Max Confidence</div>
            <div className="text-4xl font-bold text-purple-300 mt-2">
              {stats.maxConfidence}%
            </div>
          </motion.div>

          <motion.div
            className="bg-gradient-to-br from-orange-900/50 to-orange-800/50 rounded-lg p-6 border border-orange-500/50"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <div className="text-gray-400 text-sm">Duration</div>
            <div className="text-4xl font-bold text-orange-300 mt-2">
              {session.duration}s
            </div>
          </motion.div>
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-3 gap-6 mb-6">
          {/* Left: Top Gestures */}
          <div className="bg-gradient-to-br from-slate-900 to-slate-800 rounded-lg p-6">
            <h2 className="text-xl font-bold text-white mb-4">🎯 Top Gestures</h2>
            <div className="space-y-3">
              {stats.gestures.slice(0, 10).map((gesture, idx) => {
                const percentage = (gesture.count / stats.totalPredictions * 100).toFixed(1)
                return (
                  <motion.div
                    key={gesture.name}
                    className="cursor-pointer p-3 rounded-lg hover:bg-slate-700/50 transition-colors"
                    onClick={() => setSelectedGesture(gesture)}
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: idx * 0.05 }}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-semibold text-white">{gesture.name}</span>
                      <span className="text-blue-300 font-mono text-sm">{gesture.count}x</span>
                    </div>
                    <div className="w-full bg-gray-700 rounded-full h-2 overflow-hidden">
                      <motion.div
                        className="h-full bg-blue-500"
                        initial={{ width: 0 }}
                        animate={{ width: `${percentage}%` }}
                        transition={{ duration: 0.5, delay: idx * 0.05 + 0.2 }}
                      />
                    </div>
                    <div className="text-xs text-gray-400 mt-1">{percentage}%</div>
                  </motion.div>
                )
              })}
            </div>
          </div>

          {/* Center: Prediction History */}
          <div className="col-span-2">
            <PredictionHistory
              predictions={stats.displayedPredictions}
              maxVisible={20}
            />
          </div>
        </div>

        {/* Selected Gesture Details */}
        {selectedGesture && (
          <motion.div
            className="bg-gradient-to-br from-slate-900 to-slate-800 rounded-lg p-6 border-2 border-green-500/50"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
          >
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold text-white">
                {selectedGesture.name}
              </h2>
              <button
                onClick={() => setSelectedGesture(null)}
                className="text-gray-400 hover:text-white"
              >
                ✕
              </button>
            </div>

            <div className="grid grid-cols-4 gap-4">
              <div>
                <div className="text-gray-400 text-sm">Total Count</div>
                <div className="text-3xl font-bold text-green-300">
                  {selectedGesture.count}
                </div>
              </div>
              <div>
                <div className="text-gray-400 text-sm">Percentage</div>
                <div className="text-3xl font-bold text-green-300">
                  {(selectedGesture.count / stats.totalPredictions * 100).toFixed(1)}%
                </div>
              </div>
              <div>
                <div className="text-gray-400 text-sm">Occurrences</div>
                <div className="text-3xl font-bold text-green-300">
                  {selectedGesture.count}x
                </div>
              </div>
              <div>
                <div className="text-gray-400 text-sm">Ranking</div>
                <div className="text-3xl font-bold text-green-300">
                  #{stats.gestures.findIndex(g => g.name === selectedGesture.name) + 1}
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {/* Footer with Save Option */}
        <div className="mt-8 flex gap-4 justify-center">
          <button
            onClick={() => {
              // Could save to backend here
              alert('Session saved! (Feature coming soon)')
            }}
            className="px-6 py-3 bg-green-600 hover:bg-green-500 text-white rounded-lg transition-colors font-semibold"
          >
            💾 Save to History
          </button>
          <button
            onClick={() => navigate('/interpret')}
            className="px-6 py-3 bg-blue-600 hover:bg-blue-500 text-white rounded-lg transition-colors font-semibold"
          >
            🔄 New Session
          </button>
        </div>
      </div>
    </div>
  )
}
