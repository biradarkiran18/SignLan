import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { ChevronRightIcon, CheckCircleIcon, LockClosedIcon } from '@heroicons/react/24/outline'

export default function LessonCard({ lesson, isCompleted, onStart, onView }) {
  const [isHovered, setIsHovered] = useState(false)

  const getProgressColor = () => {
    if (isCompleted) return 'from-green-500 to-emerald-600'
    if (lesson.difficulty === 'beginner') return 'from-blue-500 to-blue-600'
    if (lesson.difficulty === 'intermediate') return 'from-yellow-500 to-amber-600'
    return 'from-red-500 to-rose-600'
  }

  const getDifficultyBadge = () => {
    const styles = {
      beginner: 'bg-blue-500/20 text-blue-300 border border-blue-500/30',
      intermediate: 'bg-yellow-500/20 text-yellow-300 border border-yellow-500/30',
      advanced: 'bg-red-500/20 text-red-300 border border-red-500/30',
    }
    return styles[lesson.difficulty] || styles.beginner
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      onHoverStart={() => setIsHovered(true)}
      onHoverEnd={() => setIsHovered(false)}
      className="h-full"
    >
      <div className="relative bg-gradient-to-br from-slate-700 to-slate-800 rounded-lg shadow-lg overflow-hidden h-full flex flex-col border border-slate-600/50 hover:border-slate-500 transition-colors cursor-pointer">
        {/* Header */}
        <div className={`relative h-32 bg-gradient-to-r ${getProgressColor()} p-4 flex flex-col justify-between text-white overflow-hidden`}>
          <div className="absolute inset-0 opacity-10">
            <div className="absolute -top-4 -right-4 w-24 h-24 rounded-full bg-white/20"></div>
          </div>
          <div className="relative z-10">
            <h3 className="text-xl font-bold">{lesson.title}</h3>
          </div>
          <div className="relative z-10 flex items-center justify-between">
            <span className={`text-xs px-2 py-1 rounded-full font-semibold ${getDifficultyBadge()}`}>
              {lesson.difficulty.charAt(0).toUpperCase() + lesson.difficulty.slice(1)}
            </span>
            {isCompleted && <CheckCircleIcon className="w-5 h-5" />}
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 p-4 flex flex-col justify-between">
          <div>
            <p className="text-sm text-gray-300 mb-3 line-clamp-2">{lesson.description}</p>
            <div className="bg-slate-600/30 rounded-lg p-2 mb-3">
              <div className="flex justify-between text-xs text-gray-400 mb-1">
                <span>Progress</span>
                <span className="text-yellow-400 font-semibold">{lesson.completed_gestures || 0}/{lesson.total_gestures || 0}</span>
              </div>
              <div className="w-full bg-slate-700 rounded-full h-1.5 overflow-hidden">
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: `${((lesson.completed_gestures || 0) / (lesson.total_gestures || 1)) * 100}%` }}
                  transition={{ duration: 0.5 }}
                  className="bg-gradient-to-r from-blue-500 to-cyan-400 h-full"
                ></motion.div>
              </div>
            </div>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-2 gap-2 mb-4 text-xs">
            <div className="bg-slate-600/30 rounded p-2">
              <div className="text-gray-400">Duration</div>
              <div className="text-lg font-bold text-blue-400">{lesson.estimated_duration || 5}m</div>
            </div>
            <div className="bg-slate-600/30 rounded p-2">
              <div className="text-gray-400">XP Reward</div>
              <div className="text-lg font-bold text-yellow-400">+{lesson.xp_reward || 50}</div>
            </div>
          </div>

          {/* Button */}
          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => onStart(lesson.id)}
            disabled={!lesson.is_unlocked}
            className="w-full py-2 px-4 bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 disabled:from-gray-600 disabled:to-gray-700 disabled:cursor-not-allowed text-white font-semibold rounded-lg flex items-center justify-center gap-2 transition-all"
          >
            {!lesson.is_unlocked ? (
              <>
                <LockClosedIcon className="w-4 h-4" />
                <span className="text-sm">Locked</span>
              </>
            ) : (
              <>
                <span className="text-sm">{isCompleted ? 'Review' : 'Start'}</span>
                <ChevronRightIcon className="w-4 h-4" />
              </>
            )}
          </motion.button>
        </div>
      </div>
    </motion.div>
  )
}
