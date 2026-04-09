import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { TrophyIcon, SparklesIcon } from '@heroicons/react/24/outline'

export default function Leaderboard() {
  const [leaderboard, setLeaderboard] = useState([])
  const [loading, setLoading] = useState(true)
  const [currentUser, setCurrentUser] = useState(null)
  const [timeframe, setTimeframe] = useState('all-time')

  useEffect(() => {
    fetchLeaderboard()
  }, [timeframe])

  const fetchLeaderboard = async () => {
    try {
      setLoading(true)
      const token = localStorage.getItem('auth_token')
      const response = await fetch('/api/v1/sessions/leaderboard', {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (response.ok) {
        const data = await response.json()
        setLeaderboard(data)

        // Find current user
        const userId = localStorage.getItem('user_id')
        const user = data.find(u => u.user_id === parseInt(userId))
        if (user) {
          setCurrentUser(user)
        }
      }
    } catch (err) {
      console.error('Failed to fetch leaderboard:', err)
    } finally {
      setLoading(false)
    }
  }

  const getMedalColor = (rank) => {
    if (rank === 1) return 'from-yellow-500 to-amber-600'
    if (rank === 2) return 'from-gray-400 to-gray-500'
    if (rank === 3) return 'from-orange-500 to-orange-600'
    return 'from-slate-600 to-slate-700'
  }

  const getMedalEmoji = (rank) => {
    if (rank === 1) return '🥇'
    if (rank === 2) return '🥈'
    if (rank === 3) return '🥉'
    return `#${rank}`
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-4xl mx-auto mb-8"
      >
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-4xl font-bold text-white flex items-center gap-3">
            <TrophyIcon className="w-10 h-10 text-yellow-400" />
            Leaderboard
          </h1>
          <div className="flex gap-2">
            {['all-time', 'monthly', 'weekly'].map(tf => (
              <motion.button
                key={tf}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => setTimeframe(tf)}
                className={`px-4 py-2 rounded-lg font-semibold transition-all ${
                  timeframe === tf
                    ? 'bg-gradient-to-r from-blue-500 to-cyan-500 text-white'
                    : 'bg-slate-700 text-gray-400 hover:bg-slate-600'
                }`}
              >
                {tf === 'all-time' ? 'All Time' : tf === 'monthly' ? 'Monthly' : 'Weekly'}
              </motion.button>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Current User Position */}
      {currentUser && currentUser.rank > 10 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="max-w-4xl mx-auto mb-8"
        >
          <div className="bg-gradient-to-r from-blue-500/20 to-cyan-500/20 border border-blue-500/30 rounded-lg p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-400 text-sm">Your Position</p>
                <p className="text-2xl font-bold text-blue-400">#{currentUser.rank}</p>
              </div>
              <div className="text-right">
                <p className="text-gray-400 text-sm">Your XP</p>
                <p className="text-3xl font-bold text-yellow-400">{currentUser.total_xp}</p>
              </div>
            </div>
          </div>
        </motion.div>
      )}

      {/* Leaderboard List */}
      <div className="max-w-4xl mx-auto">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 2, repeat: Infinity }}
              className="w-12 h-12 rounded-full border-4 border-slate-600 border-t-blue-500"
            ></motion.div>
          </div>
        ) : (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="space-y-3"
          >
            <AnimatePresence>
              {leaderboard.slice(0, 50).map((user, idx) => {
                const isCurrentUser = user.user_id === parseInt(localStorage.getItem('user_id'))
                const rank = idx + 1

                return (
                  <motion.div
                    key={user.user_id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: idx * 0.02 }}
                    whileHover={{ scale: 1.02, x: 10 }}
                    className={`relative overflow-hidden rounded-lg transition-all ${
                      isCurrentUser
                        ? 'border-2 border-blue-500 shadow-lg shadow-blue-500/30'
                        : 'border border-slate-600'
                    } ${isCurrentUser ? 'bg-slate-700/50' : rank <= 3 ? 'bg-slate-700/30' : 'bg-slate-700/20'}`}
                  >
                    {/* Rank Background */}
                    <div className={`absolute left-0 top-0 bottom-0 w-24 bg-gradient-to-r ${getMedalColor(rank)} opacity-10`}></div>

                    {/* Content */}
                    <div className="relative px-6 py-4 flex items-center justify-between">
                      {/* Rank and User */}
                      <div className="flex items-center gap-4 flex-1">
                        <div className="flex items-center justify-center w-12 h-12 rounded-lg bg-slate-600 text-white font-bold text-lg">
                          {getMedalEmoji(rank)}
                        </div>
                        <div className="flex-1">
                          <p className="font-bold text-white">
                            {user.username}
                            {isCurrentUser && <span className="text-blue-400 text-sm ml-2">📍 You</span>}
                          </p>
                          <p className="text-xs text-gray-500">
                            {user.total_gestures_learned || 0} gestures • {user.completed_lessons || 0} lessons
                          </p>
                        </div>
                      </div>

                      {/* Stats */}
                      <div className="flex items-center gap-6">
                        <div className="text-right">
                          <div className="text-sm text-gray-400">Streak</div>
                          <div className="text-lg font-bold text-orange-400">{user.current_streak || 0}🔥</div>
                        </div>
                        <div className="text-right">
                          <div className="text-sm text-gray-400">XP</div>
                          <div className="text-2xl font-bold text-yellow-400">{user.total_xp || 0}</div>
                        </div>
                      </div>

                      {/* Top 3 Badge */}
                      {rank <= 3 && (
                        <motion.div
                          initial={{ scale: 0 }}
                          animate={{ scale: 1 }}
                          className="absolute -top-2 -right-2"
                        >
                          <SparklesIcon className="w-8 h-8 text-yellow-400" />
                        </motion.div>
                      )}
                    </div>
                  </motion.div>
                )
              })}
            </AnimatePresence>
          </motion.div>
        )}
      </div>

      {/* Footer */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.5 }}
        className="max-w-4xl mx-auto mt-12 text-center text-gray-400 text-sm"
      >
        <p>Keep learning and climbing the ranks! 🚀</p>
      </motion.div>
    </div>
  )
}
