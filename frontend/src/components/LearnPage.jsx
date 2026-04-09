import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { MagnifyingGlassIcon, SparklesIcon } from '@heroicons/react/24/outline'
import LessonCard from './LessonCard'

export default function LearnPage() {
  const [lessons, setLessons] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedDifficulty, setSelectedDifficulty] = useState('all')
  const [userStats, setUserStats] = useState(null)

  useEffect(() => {
    fetchLessons()
    fetchUserStats()
  }, [])

  const fetchLessons = async () => {
    try {
      const token = localStorage.getItem('auth_token')
      const response = await fetch('/api/v1/lessons', {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (response.ok) {
        const data = await response.json()
        setLessons(data)
      }
    } catch (err) {
      console.error('Failed to fetch lessons:', err)
    } finally {
      setLoading(false)
    }
  }

  const fetchUserStats = async () => {
    try {
      const token = localStorage.getItem('auth_token')
      const userId = localStorage.getItem('user_id')
      const response = await fetch(`/api/v1/users/${userId}/stats`, {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (response.ok) {
        const data = await response.json()
        setUserStats(data)
      }
    } catch (err) {
      console.error('Failed to fetch user stats:', err)
    }
  }

  const handleStartLesson = (lessonId) => {
    // Navigate to lesson/quiz page
    window.location.href = `/learn/${lessonId}`
  }

  const filteredLessons = lessons.filter(lesson => {
    const matchesSearch = lesson.title.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesDifficulty = selectedDifficulty === 'all' || lesson.difficulty === selectedDifficulty
    return matchesSearch && matchesDifficulty
  })

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 p-8">
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        className="max-w-7xl mx-auto mb-8"
      >
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-4xl font-bold text-white flex items-center gap-3">
              <SparklesIcon className="w-10 h-10 text-yellow-400" />
              Learning Center
            </h1>
            <p className="text-gray-400 mt-2">Master sign language gestures step by step</p>
          </div>
          {userStats && (
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="bg-gradient-to-br from-blue-500/20 to-cyan-500/20 border border-blue-500/30 rounded-lg p-4"
            >
              <div className="text-right">
                <div className="text-3xl font-bold text-yellow-400">{userStats.total_xp || 0}</div>
                <div className="text-sm text-gray-400">Total XP</div>
                <div className="text-xs text-blue-300 mt-1">Streak: {userStats.current_streak || 0} days</div>
              </div>
            </motion.div>
          )}
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-4 gap-4 mb-8">
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-slate-700/50 border border-slate-600 rounded-lg p-4"
          >
            <div className="text-gray-400 text-sm">Lessons Completed</div>
            <div className="text-2xl font-bold text-green-400">{userStats?.completed_lessons || 0}</div>
          </motion.div>
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-slate-700/50 border border-slate-600 rounded-lg p-4"
          >
            <div className="text-gray-400 text-sm">Gestures Learned</div>
            <div className="text-2xl font-bold text-blue-400">{userStats?.total_gestures_learned || 0}</div>
          </motion.div>
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-slate-700/50 border border-slate-600 rounded-lg p-4"
          >
            <div className="text-gray-400 text-sm">Current Streak</div>
            <div className="text-2xl font-bold text-orange-400">{userStats?.current_streak || 0}🔥</div>
          </motion.div>
          <motion.div
            whileHover={{ scale: 1.02 }}
            className="bg-slate-700/50 border border-slate-600 rounded-lg p-4"
          >
            <div className="text-gray-400 text-sm">Badges Earned</div>
            <div className="text-2xl font-bold text-purple-400">{userStats?.badges_earned || 0}</div>
          </motion.div>
        </div>

        {/* Search and Filter */}
        <div className="flex flex-col sm:flex-row gap-4 mb-8">
          {/* Search */}
          <div className="relative flex-1">
            <MagnifyingGlassIcon className="absolute left-3 top-3 w-5 h-5 text-gray-500" />
            <input
              type="text"
              placeholder="Search lessons..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full bg-slate-700 text-white placeholder-gray-500 rounded-lg pl-10 pr-4 py-2 border border-slate-600 focus:border-blue-500 focus:outline-none transition-colors"
            />
          </div>

          {/* Difficulty Filter */}
          <div className="flex gap-2">
            {['all', 'beginner', 'intermediate', 'advanced'].map(diff => (
              <motion.button
                key={diff}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => setSelectedDifficulty(diff)}
                className={`px-4 py-2 rounded-lg font-semibold transition-all ${
                  selectedDifficulty === diff
                    ? 'bg-gradient-to-r from-blue-500 to-cyan-500 text-white'
                    : 'bg-slate-700 text-gray-400 hover:bg-slate-600'
                }`}
              >
                {diff === 'all' ? 'All' : diff.charAt(0).toUpperCase() + diff.slice(1)}
              </motion.button>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Lessons Grid */}
      <div className="max-w-7xl mx-auto">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 2, repeat: Infinity }}
              className="w-12 h-12 rounded-full border-4 border-slate-600 border-t-blue-500"
            ></motion.div>
          </div>
        ) : (
          <>
            <div className="mb-4 text-gray-400 text-sm">
              Showing {filteredLessons.length} of {lessons.length} lessons
            </div>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
            >
              <AnimatePresence>
                {filteredLessons.map((lesson, idx) => (
                  <LessonCard
                    key={lesson.id}
                    lesson={lesson}
                    isCompleted={userStats?.completed_lessons?.includes(lesson.id)}
                    onStart={handleStartLesson}
                  />
                ))}
              </AnimatePresence>
            </motion.div>
            {filteredLessons.length === 0 && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="text-center py-16"
              >
                <p className="text-gray-400 text-lg">No lessons found matching your criteria</p>
              </motion.div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
