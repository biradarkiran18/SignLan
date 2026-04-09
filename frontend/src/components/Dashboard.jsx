import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { SparklesIcon, FireIcon, TrendingUpIcon, BookOpenIcon } from '@heroicons/react/24/outline'

export default function Dashboard() {
  const [userStats, setUserStats] = useState(null)
  const [recentActivity, setRecentActivity] = useState([])
  const [loading, setLoading] = useState(true)
  const [streakStatus, setStreakStatus] = useState(null)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      const token = localStorage.getItem('auth_token')
      const userId = localStorage.getItem('user_id')

      // Fetch user stats
      const statsRes = await fetch(`/api/v1/users/${userId}/stats`, {
        headers: { Authorization: `Bearer ${token}` },
      })

      // Fetch recent sessions
      const sessionsRes = await fetch('/api/v1/sessions', {
        headers: { Authorization: `Bearer ${token}` },
      })

      if (statsRes.ok) {
        const data = await statsRes.json()
        setUserStats(data)
        updateStreakStatus(data.current_streak)
      }

      if (sessionsRes.ok) {
        const data = await sessionsRes.json()
        setRecentActivity(data.slice(0, 5))
      }
    } catch (err) {
      console.error('Failed to fetch dashboard data:', err)
    } finally {
      setLoading(false)
    }
  }

  const updateStreakStatus = (streak) => {
    let status = '🌅 Just started'
    let motivation = 'Keep going!'

    if (streak >= 30) {
      status = '🔥 On Fire!'
      motivation = 'You are a learning machine!'
    } else if (streak >= 14) {
      status = '🌟 Great streak!'
      motivation = 'Halfway to legend status!'
    } else if (streak >= 7) {
      status = '⚡ Strong momentum'
      motivation = 'One week done, keep it up!'
    } else if (streak >= 3) {
      status = '👍 Getting started'
      motivation = 'You can do it!'
    }

    setStreakStatus({ status, motivation })
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 flex items-center justify-center">
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity }}
          className="w-12 h-12 rounded-full border-4 border-slate-600 border-t-blue-500"
        ></motion.div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-7xl mx-auto mb-8"
      >
        <h1 className="text-4xl font-bold text-white flex items-center gap-3 mb-4">
          <SparklesIcon className="w-10 h-10 text-yellow-400" />
          Welcome Back!
        </h1>
        <p className="text-gray-400">Here's your learning overview for today</p>
      </motion.div>

      {/* Main Grid */}
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Streak Card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          whileHover={{ scale: 1.02 }}
          className="lg:col-span-1 bg-gradient-to-br from-orange-500/20 to-red-500/20 border border-orange-500/30 rounded-xl p-6 backdrop-blur"
        >
          <div className="flex items-start justify-between mb-4">
            <FireIcon className="w-8 h-8 text-orange-400" />
            <span className="text-3xl">{userStats.current_streak || 0}</span>
          </div>
          <h3 className="text-lg font-bold text-white mb-1">Current Streak</h3>
          <p className="text-sm text-gray-300 mb-3">{streakStatus?.status}</p>
          <p className="text-xs text-orange-300 font-semibold">{streakStatus?.motivation}</p>
        </motion.div>

        {/* XP Card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          whileHover={{ scale: 1.02 }}
          className="lg:col-span-1 bg-gradient-to-br from-yellow-500/20 to-amber-500/20 border border-yellow-500/30 rounded-xl p-6 backdrop-blur"
        >
          <div className="flex items-start justify-between mb-4">
            <TrendingUpIcon className="w-8 h-8 text-yellow-400" />
            <span className="text-3xl text-yellow-400 font-bold">{userStats?.total_xp || 0}</span>
          </div>
          <h3 className="text-lg font-bold text-white mb-1">Total XP</h3>
          <p className="text-sm text-gray-300">Experience points earned</p>
          <div className="mt-3 h-2 bg-slate-700 rounded-full overflow-hidden">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${Math.min((userStats?.total_xp / 10000) * 100, 100)}%` }}
              transition={{ duration: 1 }}
              className="bg-gradient-to-r from-yellow-400 to-amber-500 h-full"
            ></motion.div>
          </div>
        </motion.div>

        {/* Progress Card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          whileHover={{ scale: 1.02 }}
          className="lg:col-span-1 bg-gradient-to-br from-blue-500/20 to-cyan-500/20 border border-blue-500/30 rounded-xl p-6 backdrop-blur"
        >
          <div className="flex items-start justify-between mb-4">
            <BookOpenIcon className="w-8 h-8 text-blue-400" />
            <span className="text-3xl text-blue-400 font-bold">{userStats?.completed_lessons || 0}</span>
          </div>
          <h3 className="text-lg font-bold text-white mb-1">Lessons Complete</h3>
          <p className="text-sm text-gray-300">{userStats?.total_gestures_learned || 0} gestures learned</p>
        </motion.div>
      </div>

      {/* Stats Section */}
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Detailed Stats */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-slate-700/50 border border-slate-600 rounded-xl p-6"
        >
          <h2 className="text-xl font-bold text-white mb-6">Performance Metrics</h2>
          <div className="space-y-4">
            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-gray-400">Average Accuracy</span>
                <span className="text-lg font-bold text-green-400">{userStats?.average_accuracy || 0}%</span>
              </div>
              <div className="h-2 bg-slate-600 rounded-full overflow-hidden">
                <div
                  className="bg-gradient-to-r from-green-500 to-emerald-500 h-full transition-all"
                  style={{ width: `${userStats?.average_accuracy || 0}%` }}
                ></div>
              </div>
            </div>

            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-gray-400">Learning Progress</span>
                <span className="text-lg font-bold text-cyan-400">
                  {Math.round(((userStats?.total_gestures_learned || 0) / 300) * 100)}%
                </span>
              </div>
              <div className="h-2 bg-slate-600 rounded-full overflow-hidden">
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: `${((userStats?.total_gestures_learned || 0) / 300) * 100}%` }}
                  transition={{ duration: 1 }}
                  className="bg-gradient-to-r from-cyan-500 to-blue-500 h-full"
                ></motion.div>
              </div>
            </div>

            <div>
              <div className="flex justify-between items-center mb-2">
                <span className="text-gray-400">Quiz Completion</span>
                <span className="text-lg font-bold text-purple-400">{userStats?.quiz_completion || 0}%</span>
              </div>
              <div className="h-2 bg-slate-600 rounded-full overflow-hidden">
                <div
                  className="bg-gradient-to-r from-purple-500 to-pink-500 h-full"
                  style={{ width: `${userStats?.quiz_completion || 0}%` }}
                ></div>
              </div>
            </div>
          </div>
        </motion.div>

        {/* Quick Links */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-slate-700/50 border border-slate-600 rounded-xl p-6"
        >
          <h2 className="text-xl font-bold text-white mb-6">Quick Links</h2>
          <div className="grid grid-cols-2 gap-4">
            {[
              { label: 'Learn', path: '/learn', icon: '📚' },
              { label: 'Interpret', path: '/interpret', icon: '🎥' },
              { label: 'Leaderboard', path: '/leaderboard', icon: '🏆' },
              { label: 'Badges', path: '/badges', icon: '⭐' },
            ].map((link, idx) => (
              <motion.a
                key={link.path}
                href={link.path}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.5 + idx * 0.05 }}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                className="bg-slate-600 hover:bg-slate-500 rounded-lg p-4 text-center transition-all"
              >
                <div className="text-3xl mb-2">{link.icon}</div>
                <div className="text-sm font-semibold text-white">{link.label}</div>
              </motion.a>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Recent Activity */}
      {recentActivity.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="max-w-7xl mx-auto mt-6 bg-slate-700/50 border border-slate-600 rounded-xl p-6"
        >
          <h2 className="text-xl font-bold text-white mb-4">Recent Activity</h2>
          <div className="space-y-3">
            <AnimatePresence>
              {recentActivity.map((session, idx) => (
                <motion.div
                  key={session.id}
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.6 + idx * 0.05 }}
                  className="flex items-center justify-between p-3 bg-slate-600/30 rounded-lg"
                >
                  <div>
                    <p className="text-white font-semibold">Gesture Recognition Session</p>
                    <p className="text-xs text-gray-400">
                      {new Date(session.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-white font-bold">
                      {session.total_predictions || 0} gestures
                    </p>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        </motion.div>
      )}
    </div>
  )
}
