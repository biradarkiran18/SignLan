/**
 * GestureDisplay Component
 * 
 * Shows the current gesture prediction with confidence score,
 * alternative predictions, and inference time.
 */

import React from 'react'
import { motion, AnimatePresence } from 'framer-motion'

export default function GestureDisplay({ 
  prediction, 
  isLoading = false,
  confidence_threshold = 0.5 
}) {
  if (!prediction) {
    return (
      <div className="bg-gradient-to-br from-slate-900 to-slate-800 rounded-lg p-8 text-center">
        <div className="text-gray-400 text-lg">Waiting for prediction...</div>
        <div className="text-sm text-gray-500 mt-2">Buffer needs 32 frames to start</div>
      </div>
    )
  }

  const { gesture, confidence, top5 = [], inference_time_ms, confidence_threshold_met } = prediction
  const confidencePercent = (confidence * 100).toFixed(1)
  const isValid = confidence_threshold_met

  return (
    <motion.div
      className={`rounded-lg p-8 ${
        isValid 
          ? 'bg-gradient-to-br from-green-900/50 to-emerald-900/50 border-2 border-green-500' 
          : 'bg-gradient-to-br from-yellow-900/50 to-orange-900/50 border-2 border-yellow-500'
      }`}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
    >
      {/* Main prediction */}
      <div className="text-center mb-8">
        <motion.div
          className="text-5xl font-bold text-white mb-4"
          initial={{ scale: 0.8 }}
          animate={{ scale: 1 }}
          transition={{ duration: 0.2 }}
        >
          {gesture}
        </motion.div>

        {/* Confidence bar */}
        <div className="mb-4">
          <div className="flex justify-between items-center mb-2">
            <span className="text-gray-300 text-sm">Confidence</span>
            <span className={`text-2xl font-bold ${confidence_threshold_met ? 'text-green-400' : 'text-yellow-400'}`}>
              {confidencePercent}%
            </span>
          </div>
          <div className="w-full bg-gray-700 rounded-full h-3 overflow-hidden">
            <motion.div
              className={`h-full ${
                confidence_threshold_met ? 'bg-green-500' : 'bg-yellow-500'
              }`}
              initial={{ width: 0 }}
              animate={{ width: `${confidence * 100}%` }}
              transition={{ duration: 0.4, ease: 'easeOut' }}
            />
          </div>
        </div>

        {/* Status badge */}
        <div className="inline-block">
          <motion.div
            className={`px-4 py-2 rounded-full text-sm font-semibold flex items-center gap-2 ${
              confidence_threshold_met
                ? 'bg-green-500/20 text-green-300 border border-green-500/50'
                : 'bg-yellow-500/20 text-yellow-300 border border-yellow-500/50'
            }`}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.2 }}
          >
            <div className={`w-2 h-2 rounded-full ${confidence_threshold_met ? 'bg-green-400 animate-pulse' : 'bg-yellow-400'}`} />
            {confidence_threshold_met ? 'Valid' : `Low confidence (< ${(confidence_threshold * 100).toFixed(0)}%)`}
          </motion.div>
        </div>
      </div>

      {/* Inference time and threshold */}
      <div className="grid grid-cols-2 gap-4 text-center text-sm mb-6 pb-6 border-b border-gray-600">
        <div>
          <div className="text-gray-400">Inference Time</div>
          <div className="text-xl font-mono text-white">{inference_time_ms?.toFixed(1)}ms</div>
        </div>
        <div>
          <div className="text-gray-400">Threshold</div>
          <div className="text-xl font-mono text-white">{(confidence_threshold * 100).toFixed(0)}%</div>
        </div>
      </div>

      {/* Top-5 alternatives */}
      {top5 && top5.length > 1 && (
        <div>
          <h3 className="text-gray-300 text-sm font-semibold mb-3">Top Predictions</h3>
          <div className="space-y-2">
            <AnimatePresence>
              {top5.slice(0, 5).map((item, idx) => {
                const [gestureName, conf] = item
                const isTop = idx === 0

                return (
                  <motion.div
                    key={gestureName}
                    className={`flex items-center justify-between p-3 rounded ${
                      isTop
                        ? 'bg-green-500/20 border border-green-500/50'
                        : 'bg-gray-700/50 border border-gray-600/50'
                    }`}
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: idx * 0.05 }}
                  >
                    <div className="flex items-center gap-3">
                      <div className={`w-6 h-6 rounded flex items-center justify-center text-xs font-bold ${
                        isTop ? 'bg-green-500 text-white' : 'bg-gray-600 text-gray-300'
                      }`}>
                        #{idx + 1}
                      </div>
                      <span className="text-gray-200">{gestureName}</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <div className="w-24 h-2 bg-gray-700 rounded-full overflow-hidden">
                        <motion.div
                          className={`h-full ${isTop ? 'bg-green-500' : 'bg-blue-500'}`}
                          initial={{ width: 0 }}
                          animate={{ width: `${conf * 100}%` }}
                          transition={{ duration: 0.4 }}
                        />
                      </div>
                      <span className="text-gray-300 text-sm font-mono w-12 text-right">
                        {(conf * 100).toFixed(0)}%
                      </span>
                    </div>
                  </motion.div>
                )
              })}
            </AnimatePresence>
          </div>
        </div>
      )}
    </motion.div>
  )
}
