/**
 * PredictionHistory Component
 * 
 * Shows a scrollable history of recent gesture predictions with
 * timestamps, confidence scores, and gesture names.
 */

import React, { useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

export default function PredictionHistory({ predictions = [], maxVisible = 10 }) {
  const scrollRef = useRef(null)

  // Auto-scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [predictions])

  const recentPredictions = predictions.slice(-maxVisible)
  const totalCount = predictions.length

  const getConfidenceColor = (confidence) => {
    if (confidence >= 0.8) return 'text-green-400'
    if (confidence >= 0.6) return 'text-yellow-400'
    return 'text-orange-400'
  }

  const getConfidenceBgColor = (confidence) => {
    if (confidence >= 0.8) return 'bg-green-500/20 border-green-500/50'
    if (confidence >= 0.6) return 'bg-yellow-500/20 border-yellow-500/50'
    return 'bg-orange-500/20 border-orange-500/50'
  }

  return (
    <div className="bg-gradient-to-br from-slate-900 to-slate-800 rounded-lg p-6 h-96 flex flex-col">
      {/* Header */}
      <div className="flex justify-between items-center mb-4 pb-4 border-b border-gray-700">
        <h3 className="text-lg font-semibold text-white">Prediction History</h3>
        <div className="bg-blue-500/20 border border-blue-500/50 rounded-full px-3 py-1">
          <span className="text-sm font-mono text-blue-300">{totalCount} total</span>
        </div>
      </div>

      {/* Predictions list */}
      <div
        ref={scrollRef}
        className="flex-1 overflow-y-auto space-y-2 pr-2"
        style={{ scrollBehavior: 'smooth' }}
      >
        <AnimatePresence mode="popLayout">
          {recentPredictions.length === 0 ? (
            <div className="flex items-center justify-center h-full text-gray-500">
              <div className="text-center">
                <div className="text-4xl mb-2">📋</div>
                <div className="text-sm">No predictions yet</div>
                <div className="text-xs mt-1">Predictions will appear here</div>
              </div>
            </div>
          ) : (
            recentPredictions.map((pred, idx) => {
              const {
                gesture = '?',
                confidence = 0,
                frame_number = 0,
                timestamp
              } = pred

              const confidencePercent = (confidence * 100).toFixed(0)
              const timeDisplay = timestamp
                ? new Date(timestamp).toLocaleTimeString()
                : 'N/A'

              return (
                <motion.div
                  key={`${gesture}-${idx}-${frame_number}`}
                  className={`p-3 rounded-lg border transition-all ${getConfidenceBgColor(confidence)}`}
                  initial={{ opacity: 0, x: -20, height: 0 }}
                  animate={{ opacity: 1, x: 0, height: 'auto' }}
                  exit={{ opacity: 0, x: 20 }}
                  transition={{ duration: 0.2 }}
                  layout
                >
                  <div className="flex items-center justify-between">
                    {/* Gesture info */}
                    <div className="flex-1">
                      <div className="font-semibold text-white text-sm">
                        {gesture}
                      </div>
                      <div className="text-xs text-gray-400 mt-1">
                        Frame #{frame_number} • {timeDisplay}
                      </div>
                    </div>

                    {/* Confidence badge */}
                    <div className="ml-4 flex items-center gap-2">
                      <div className="text-right">
                        <div className={`font-bold text-sm ${getConfidenceColor(confidence)}`}>
                          {confidencePercent}%
                        </div>
                      </div>
                      <div className="w-8 h-8 rounded-lg bg-gray-700 flex items-center justify-center">
                        {confidence >= 0.8 && <span className="text-lg">✓</span>}
                        {confidence < 0.8 && confidence >= 0.5 && <span className="text-lg">◐</span>}
                        {confidence < 0.5 && <span className="text-lg">○</span>}
                      </div>
                    </div>
                  </div>

                  {/* Mini confidence bar */}
                  <div className="mt-2 h-1 bg-gray-700 rounded-full overflow-hidden">
                    <motion.div
                      className={`h-full ${
                        confidence >= 0.8
                          ? 'bg-green-500'
                          : confidence >= 0.6
                          ? 'bg-yellow-500'
                          : 'bg-orange-500'
                      }`}
                      initial={{ width: 0 }}
                      animate={{ width: `${confidence * 100}%` }}
                      transition={{ duration: 0.3 }}
                    />
                  </div>
                </motion.div>
              )
            })
          )}
        </AnimatePresence>
      </div>

      {/* Footer stats */}
      {totalCount > maxVisible && (
        <div className="mt-4 pt-4 border-t border-gray-700 text-xs text-gray-400">
          Showing last {recentPredictions.length} of {totalCount} predictions
        </div>
      )}
    </div>
  )
}
