/**
 * BufferStatus Component
 * 
 * Shows the real-time frame buffer fill status as frames accumulate.
 * Displays 32-frame ring buffer visualization with current/capacity indicators.
 */

import React from 'react'
import { motion } from 'framer-motion'

export default function BufferStatus({ status, isStreaming = false }) {
  if (!status) return null

  const { current = 0, capacity = 32, progress_percent = 0 } = status
  const isBufferReady = current >= capacity

  // Create individual frame indicators
  const frames = Array.from({ length: capacity }, (_, i) => i < current)

  return (
    <div className="bg-gradient-to-br from-slate-900 to-slate-800 rounded-lg p-6">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <h3 className="text-lg font-semibold text-white">Frame Buffer</h3>
        <div className="flex items-center gap-2">
          <div className={`w-2 h-2 rounded-full ${isStreaming ? 'bg-blue-400 animate-pulse' : 'bg-gray-500'}`} />
          <span className="text-sm text-gray-400">
            {isStreaming ? 'Streaming' : 'Idle'}
          </span>
        </div>
      </div>

      {/* Progress bar */}
      <div className="mb-6">
        <div className="flex justify-between items-center mb-2">
          <span className="text-sm text-gray-400">Progress</span>
          <span className={`text-lg font-bold font-mono ${
            isBufferReady ? 'text-green-400' : 'text-blue-400'
          }`}>
            {current}/{capacity}
          </span>
        </div>
        <div className="relative w-full bg-gray-700 rounded-full h-4 overflow-hidden">
          <motion.div
            className={`h-full rounded-full transition-all duration-300 ${
              isBufferReady ? 'bg-gradient-to-r from-green-500 to-emerald-500' : 'bg-gradient-to-r from-blue-500 to-cyan-500'
            }`}
            animate={{ width: `${progress_percent}%` }}
            transition={{ duration: 0.1 }}
          />
        </div>
      </div>

      {/* Percentage */}
      <div className="text-center mb-6">
        <motion.div
          className={`text-4xl font-bold ${
            isBufferReady ? 'text-green-400' : 'text-blue-400'
          }`}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          {progress_percent.toFixed(0)}%
        </motion.div>
        <div className="text-xs text-gray-400 mt-1">
          {isBufferReady ? '✓ Buffer Ready - Inferencing' : 'Accumulating frames...'}
        </div>
      </div>

      {/* Frame indicators grid */}
      <div className="grid grid-cols-8 gap-1.5">
        {frames.map((filled, idx) => (
          <motion.div
            key={idx}
            className={`aspect-square rounded-sm transition-all ${
              filled ? 'bg-green-500 shadow-lg shadow-green-500/50' : 'bg-gray-700'
            }`}
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{
              opacity: 1,
              scale: filled ? 1 : 0.9,
            }}
            transition={{
              delay: filled ? idx * 0.02 : 0,
              duration: 0.2
            }}
          />
        ))}
      </div>

      {/* Information */}
      <div className="mt-6 pt-4 border-t border-gray-700">
        <div className="text-xs text-gray-500 space-y-1">
          <div>• Need 32 frames (~1.07s @ 30 FPS)</div>
          <div>• Buffer fills automatically as video streams</div>
          <div>• Predictions start when buffer is full</div>
        </div>
      </div>

      {/* Status badge */}
      <div className="mt-4">
        <motion.div
          className={`px-4 py-2 rounded-lg text-center text-sm font-semibold ${
            isBufferReady
              ? 'bg-green-500/20 border border-green-500/50 text-green-300'
              : 'bg-blue-500/20 border border-blue-500/50 text-blue-300'
          }`}
          initial={{ opacity: 0, y: 5 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          {isBufferReady ? '🟢 Ready to infer' : '🔵 Buffering...'}
        </motion.div>
      </div>
    </div>
  )
}
